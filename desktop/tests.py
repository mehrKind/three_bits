import uuid
from django.utils import timezone
from rest_framework.test import APITestCase
from accounts.models import User
from addresses.models import Address
from catalog.models import Category, Product
from orders.models import Order, OrderItem
from cart.models import Cart, CartItem
from .models import ProductAccount, CounterSale, OnlineAllocation


class DesktopTests(APITestCase):
    def test_automatic_stable_barcodes_and_labels(self):
        a = Product.objects.create(category=self.category, name='A', slug='a', sku='A', price=10)
        b = Product.objects.create(category=self.category, name='B', slug='b', sku='B', price=10)
        self.assertNotEqual(a.barcode, b.barcode)
        old = a.barcode
        a.stock = 50
        a.save()
        self.assertEqual(a.barcode, old)
        response = self.client.get(f'/api/v1/desktop/labels/{a.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(old, response.data['svg'])

    def test_discount_snapshot_and_loss(self):
        payload = {'request_id': str(uuid.uuid4()), 'lines': [{'productId': self.product.pk, 'quantity': 2, 'expectedPrice': 500, 'discount': 250}]}
        response = self.client.post('/api/v1/desktop/sales/', payload, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        line = CounterSale.objects.get().lines[0]
        self.assertEqual(line['price'], 250)
        self.assertEqual(line['discount'], 250)
        self.assertEqual((line['price']-line['cost'])*line['quantity'], -100)
        payload['request_id'] = str(uuid.uuid4())
        payload['lines'][0]['discount'] = 501
        self.assertEqual(self.client.post('/api/v1/desktop/sales/', payload, format='json').status_code, 400)
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_user(phone='09120000001', password='test-pass-strong', is_staff=True)
        cls.customer = User.objects.create_user(phone='09120000002', password='customer-pass')
        cls.category = Category.objects.create(name='آزمایش', slug='desktop-test')
        cls.product = Product.objects.create(category=cls.category, name='کالا', slug='desktop-item', sku='DT1', price=500, stock=4)
        ProductAccount.objects.create(product=cls.product, partner=0, cost=300, initial_stock=4)

    def setUp(self):
        self.client.force_authenticate(self.staff)

    def sell(self, quantity=1, price=500, request_id=None, extra=None):
        return self.client.post('/api/v1/desktop/sales/', {
            'request_id': str(request_id or uuid.uuid4()),
            'lines': [{'productId': self.product.pk, 'quantity': quantity, 'expectedPrice': price}, *(extra or [])],
        }, format='json')

    def test_staff_only_and_password_login(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get('/api/v1/desktop/state/').status_code, 401)
        login = self.client.post('/api/v1/desktop/login/', {'phone': self.staff.phone, 'password': 'test-pass-strong'})
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + login.data['access'])
        self.assertEqual(self.client.get('/api/v1/desktop/state/').status_code, 200)
        self.client.credentials()
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.client.get('/api/v1/desktop/state/').status_code, 403)
        login = self.client.post('/api/v1/desktop/login/', {'phone': self.customer.phone, 'password': 'customer-pass'})
        self.assertEqual(login.status_code, 403)

    def test_sale_idempotency_stock_and_price_snapshot(self):
        key = uuid.uuid4()
        self.assertEqual(self.sell(quantity=2, request_id=key).status_code, 201)
        self.assertEqual(self.sell(quantity=2, request_id=key).status_code, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 2)
        self.assertEqual(CounterSale.objects.count(), 1)
        ProductAccount.objects.filter(product=self.product).update(cost=999)
        self.assertEqual(CounterSale.objects.get().lines[0]['cost'], 300)
        self.assertEqual(self.sell(quantity=1, request_id=key).status_code, 409)
        self.assertEqual(self.client.get('/api/v1/catalog/products/%s/' % self.product.pk).data['data']['stock'], 2)

    def test_rejects_stale_price_and_duplicate_line_oversell(self):
        self.assertEqual(self.sell(price=499).status_code, 409)
        self.assertEqual(self.sell(quantity=3, extra=[{'productId': self.product.pk, 'quantity': 2, 'expectedPrice': 500}]).status_code, 409)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 4)
        self.assertEqual(CounterSale.objects.count(), 0)
        self.assertEqual(self.sell(quantity=-1).status_code, 400)
        self.assertEqual(self.sell(quantity=True).status_code, 400)

    def test_new_product_and_existing_assignment(self):
        response = self.client.post('/api/v1/desktop/products/', {'name': 'جدید', 'barcode': 'NEW1', 'category': self.category.pk, 'partner': 2, 'cost': 100, 'price': 200, 'stock': 5}, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        account = ProductAccount.objects.get(product_id=response.data['id'])
        self.assertFalse(account.opening_balance)
        self.assertEqual(account.product.stock, 5)
        public = self.client.get('/api/v1/catalog/products/%s/' % account.product_id).data['data']
        self.assertNotIn('cost', public)
        self.assertNotIn('partner', public)
        old = Product.objects.create(category=self.category, name='قدیمی', slug='old', sku='OLD', price=100, stock=2)
        response = self.client.post('/api/v1/desktop/products/', {'existing_id': old.pk, 'partner': 1, 'cost': 50}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertTrue(ProductAccount.objects.get(product=old).opening_balance)
        old.refresh_from_db()
        self.assertEqual(old.stock, 2)

    def test_online_snapshot_and_paid_only_reporting(self):
        address = Address.objects.create(user=self.customer, title='خانه', receiver_name='تست', phone=self.customer.phone, province='تهران', city='تهران', address='آدرس', postal_code='1234567890')
        order = Order.objects.create(user=self.customer, address=address, status='pending', receiver_name='تست', receiver_phone=self.customer.phone, province='تهران', city='تهران', address_text='آدرس', postal_code='1234567890')
        item = OrderItem.objects.create(order=order, product=self.product, product_name='کالا', price=500, quantity=1, total_price=500)
        self.assertEqual(OnlineAllocation.objects.get(item=item).cost, 300)
        self.assertEqual(len(self.client.get('/api/v1/desktop/state/').data['sales']), 0)
        order.status = 'paid'
        order.save()
        ProductAccount.objects.filter(product=self.product).update(cost=999)
        sale = self.client.get('/api/v1/desktop/state/').data['sales'][0]
        self.assertEqual(sale['channel'], 'online')
        self.assertEqual(sale['lines'][0]['cost'], 300)
        order.status = 'refunded'
        order.save()
        self.assertEqual(len(self.client.get('/api/v1/desktop/state/').data['sales']), 0)

    def test_online_reservation_blocks_counter_overselling(self):
        address = Address.objects.create(user=self.customer, title='خانه', receiver_name='تست', phone=self.customer.phone, province='تهران', city='تهران', address='آدرس', postal_code='1234567890')
        cart = Cart.objects.create(user=self.customer)
        CartItem.objects.create(cart=cart, product=self.product, quantity=3)
        self.client.force_authenticate(self.customer)
        response = self.client.post('/api/v1/orders/', {'address_id': address.pk}, format='json')
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(OnlineAllocation.objects.count(), 1)
        self.client.force_authenticate(self.staff)
        self.assertEqual(self.sell(quantity=2).status_code, 409)
        self.assertEqual(self.sell(quantity=1).status_code, 201)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 0)

    def test_catalog_revision_tracks_both_interfaces(self):
        def revision():
            return self.client.get('/api/v1/catalog/revision/').data['revision']
        before = revision()
        self.assertEqual(self.sell().status_code, 201)
        after = revision()
        self.assertNotEqual(before, after)
        Product.objects.filter(pk=self.product.pk).update(price=700)
        self.assertNotEqual(after, revision())
        state = self.client.get('/api/v1/desktop/state/').data
        self.assertEqual(state['products'][0]['price'], 700)
        self.assertEqual(state['sales'][0]['lines'][0]['price'], 500)
        Product.objects.filter(pk=self.product.pk).update(is_active=False)
        self.assertEqual(self.client.get('/api/v1/desktop/state/').data['products'], [])

    def test_admin_cannot_overwrite_a_counter_sale(self):
        from catalog.forms import ProductAdminForm
        old = ProductAdminForm(instance=self.product).initial
        self.assertEqual(self.sell().status_code, 201)
        product = Product.objects.get(pk=self.product.pk)
        form = ProductAdminForm(data=old, instance=product)
        self.assertFalse(form.is_valid())
        self.assertIn('stock', form.errors)
        self.assertEqual(Product.objects.get(pk=self.product.pk).stock, 3)
        old['stock'] = old['original_stock'] = 3
        fresh = ProductAdminForm(data=old, instance=product)
        self.assertTrue(fresh.is_valid(), fresh.errors)
