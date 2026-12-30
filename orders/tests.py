import uuid
from datetime import timedelta
from django.utils import timezone
from rest_framework.test import APITestCase
from accounts.models import User
from addresses.models import Address
from cart.models import Cart, CartItem
from catalog.models import Category, Product
from wallet.models import Wallet, WalletTransaction
from payments.models import Payment
from payments.services import PaymentService
from .models import Order
from .services import OrderService

class CheckoutTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(phone="09123456789")
        cls.other = User.objects.create_user(phone="09111111111")
        category = Category.objects.create(name="Category", slug="category")
        cls.product = Product.objects.create(category=category, name="Product", slug="product", sku="P1", price=125000, stock=5)
        cls.address = Address.objects.create(user=cls.user, title="Home", receiver_name="Ali", phone=cls.user.phone, province="Tehran", city="Tehran", address="Street 1", postal_code="1234567890")
    def setUp(self):
        self.client.force_authenticate(self.user)
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=self.cart, product=self.product, quantity=2)
        self.base = "/api/v1/orders/"
    def signature(self): return self.client.get("/api/v1/cart/").data["data"]["signature"]
    def create(self, **extra): return self.client.post(self.base, {"address_id": self.address.pk, **extra}, format="json")
    def order(self):
        response = self.create()
        self.assertEqual(response.status_code, 201, response.data)
        return Order.objects.get(pk=response.data["data"]["id"])
    def test_server_prices_stock_reservation_and_address_snapshot(self):
        response = self.create(cart_signature=self.signature(), total_price=1, shipping_cost=1, discount=99999)
        self.assertEqual(response.status_code, 201, response.data)
        order = Order.objects.get()
        self.assertEqual(order.total_price, 250000)
        self.assertEqual(order.shipping_cost, 0)
        self.assertEqual(order.discount, 0)
        self.assertEqual(order.items.get().quantity, 2)
        self.assertFalse(self.cart.items.exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        Address.objects.filter(pk=self.address.pk).update(address="Changed")
        order.refresh_from_db()
        self.assertEqual(order.address_text, "Street 1")
        self.assertGreater(order.expires_at, timezone.now())
    def test_stale_price_requires_review_without_side_effects(self):
        signature = self.signature()
        Product.objects.filter(pk=self.product.pk).update(price=130000)
        self.assertEqual(self.create(cart_signature=signature).status_code, 409)
        self.assertFalse(Order.objects.exists())
        self.assertEqual(self.cart.items.get().quantity, 2)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)
    def test_insufficient_stock_preserves_entire_cart(self):
        product = Product.objects.create(category=self.product.category, name="Other", slug="other", sku="P2", price=100, stock=0)
        CartItem.objects.create(cart=self.cart, product=product, quantity=1)
        self.assertEqual(self.create().status_code, 400)
        self.assertFalse(Order.objects.exists())
        self.assertEqual(self.cart.items.count(), 2)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)
    def test_idempotent_retry_does_not_consume_new_cart(self):
        request_id = str(uuid.uuid4())
        first = self.create(request_id=request_id)
        CartItem.objects.create(cart=self.cart, product=self.product, quantity=1)
        second = self.create(request_id=request_id)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.data["data"]["id"], first.data["data"]["id"])
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(self.cart.items.get().quantity, 1)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
    def test_invalid_input_other_address_and_empty_cart(self):
        self.assertEqual(self.create(address_id="bad").status_code, 400)
        self.assertEqual(self.create(request_id="bad").status_code, 400)
        Address.objects.filter(pk=self.address.pk).update(user=self.other)
        self.assertEqual(self.create().status_code, 404)
        Address.objects.filter(pk=self.address.pk).update(user=self.user)
        self.cart.items.all().delete()
        self.assertEqual(self.create().status_code, 400)
    def test_orders_are_private(self):
        order = self.order()
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(f"{self.base}{order.pk}/").status_code, 404)
        self.assertEqual(self.client.patch(f"{self.base}{order.pk}/cancel/").status_code, 404)
        self.assertEqual(self.client.post(f"{self.base}{order.pk}/pay-wallet/").status_code, 404)
        self.assertEqual(self.client.get(self.base).data["data"], [])
    def test_cancellation_restores_stock_once(self):
        order = self.order()
        payment = Payment.objects.create(user=self.user, order=order, gateway="mock", amount=order.total_price)
        url = f"{self.base}{order.pk}/cancel/"
        self.assertEqual(self.client.patch(url).status_code, 200)
        self.assertEqual(self.client.patch(url).status_code, 400)
        self.product.refresh_from_db(); payment.refresh_from_db()
        self.assertEqual(self.product.stock, 5)
        self.assertEqual(payment.status, "cancelled")
    def test_expiry_restores_stock_once(self):
        order = self.order()
        Order.objects.filter(pk=order.pk).update(expires_at=timezone.now()-timedelta(seconds=1))
        self.assertEqual(self.client.get(f"{self.base}{order.pk}/").data["data"]["status"], "expired")
        OrderService.expire_order(order.pk)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)
    def test_wallet_payment_debits_once(self):
        order = self.order()
        wallet = Wallet.objects.create(user=self.user, balance=300000)
        url = f"{self.base}{order.pk}/pay-wallet/"
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(self.client.post(url).status_code, 400)
        wallet.refresh_from_db(); order.refresh_from_db()
        self.assertEqual(wallet.balance, 50000)
        self.assertEqual(order.status, "paid")
        self.assertEqual(WalletTransaction.objects.filter(order=order).count(), 1)
        self.assertEqual(Payment.objects.filter(order=order, status="success").count(), 1)
    def test_insufficient_wallet_balance_and_expired_order(self):
        order = self.order()
        wallet = Wallet.objects.create(user=self.user, balance=100)
        url = f"{self.base}{order.pk}/pay-wallet/"
        self.assertEqual(self.client.post(url).status_code, 400)
        self.assertFalse(WalletTransaction.objects.exists())
        Order.objects.filter(pk=order.pk).update(expires_at=timezone.now()-timedelta(seconds=1))
        self.assertEqual(self.client.post(url).status_code, 400)
        wallet.refresh_from_db(); self.product.refresh_from_db()
        self.assertEqual(wallet.balance, 100)
        self.assertEqual(self.product.stock, 5)
    def test_simulation_endpoints_are_unavailable(self):
        order = self.order()
        for path in [f'payments/orders/{order.pk}/pay/', 'payments/mock/abc/success/', 'payments/mock/abc/failed/', 'wallet/top-up/']:
            self.assertEqual(self.client.post('/api/v1/' + path, {'amount': 1000}).status_code, 404)
        order.refresh_from_db()
        self.assertEqual(order.status, 'pending')
        self.assertFalse(Payment.objects.exists())

    def test_stock_update_failure_rolls_back_prior_items_and_order(self):
        from unittest.mock import patch
        from django.db.models.query import QuerySet
        second = Product.objects.create(category=self.product.category, name="Other", slug="other", sku="P2", price=100, stock=2)
        CartItem.objects.create(cart=self.cart, product=second, quantity=1)
        original = QuerySet.update
        updates = []
        def fail_second(queryset, **kwargs):
            if "stock" in kwargs:
                updates.append(1)
                if len(updates) == 2: return 0
            return original(queryset, **kwargs)
        with patch.object(QuerySet, "update", new=fail_second):
            self.assertEqual(self.create().status_code, 400)
        self.assertEqual(len(updates), 2)
        self.assertFalse(Order.objects.exists())
        self.assertEqual(self.cart.items.count(), 2)
        self.product.refresh_from_db(); second.refresh_from_db()
        self.assertEqual(self.product.stock, 5)
        self.assertEqual(second.stock, 2)

    def test_abandoned_reservations_release_stock_for_other_buyers(self):
        order = self.order()
        Order.objects.filter(pk=order.pk).update(expires_at=timezone.now()-timedelta(seconds=1))
        self.client.force_authenticate(self.other)
        response = self.client.post("/api/v1/cart/add/", {"product_id": self.product.pk, "quantity": 5})
        self.assertEqual(response.status_code, 200, response.data)
        order.refresh_from_db(); self.product.refresh_from_db()
        self.assertEqual(order.status, "expired")
        self.assertEqual(self.product.stock, 5)
