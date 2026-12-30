from rest_framework.test import APITestCase
from accounts.models import User
from catalog.models import Category, Product
from .models import Cart, CartItem

class CartTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(phone="09123456789")
        cls.other = User.objects.create_user(phone="09111111111")
        cls.category = Category.objects.create(name="Category", slug="category")
        cls.product = Product.objects.create(category=cls.category, name="Product", slug="product", sku="P1", price=125000, stock=5)
    def setUp(self):
        self.client.force_authenticate(self.user)
        self.base = "/api/v1/cart/"
    def add(self, quantity=1, **extra):
        return self.client.post(self.base + "add/", {"product_id": self.product.pk, "quantity": quantity, **extra}, format="json")
    def test_authentication_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.base).status_code, 401)
        self.assertEqual(self.add().status_code, 401)
    def test_cart_lifecycle_and_server_totals(self):
        response = self.add(2)
        self.assertEqual(response.status_code, 200, response.data)
        cart = response.data["data"]
        self.assertEqual(cart["total_items"], 2)
        self.assertEqual(cart["total_price"], 250000)
        self.assertEqual(self.add(1).data["data"]["total_items"], 3)
        item_id = cart["items"][0]["id"]
        response = self.client.patch(f"{self.base}items/{item_id}/", {"quantity": 4}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(cart["signature"], response.data["data"]["signature"])
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)
        self.assertEqual(self.client.delete(f"{self.base}items/{item_id}/delete/").data["data"]["total_items"], 0)
        self.add()
        self.assertEqual(self.client.delete(self.base + "clear/").data["data"]["items"], [])
    def test_invalid_quantities_and_ids(self):
        for value in [0, -1, 1.5, True, None, "abc", 2147483648]:
            with self.subTest(value=value): self.assertEqual(self.add(value).status_code, 400)
        self.assertEqual(self.add(product_id="bad").status_code, 400)
        self.assertEqual(self.add(product_id=9999).status_code, 404)
        self.assertFalse(CartItem.objects.exists())
    def test_stock_limits_include_existing_quantity(self):
        self.assertEqual(self.add(4).status_code, 200)
        self.assertEqual(self.add(2).status_code, 400)
        self.assertEqual(CartItem.objects.get().quantity, 4)
    def test_cart_ownership(self):
        cart = Cart.objects.create(user=self.other)
        item = CartItem.objects.create(cart=cart, product=self.product, quantity=2)
        self.assertEqual(self.client.patch(f"{self.base}items/{item.pk}/", {"quantity": 1}).status_code, 404)
        self.assertEqual(self.client.delete(f"{self.base}items/{item.pk}/delete/").status_code, 404)
        item.refresh_from_db()
        self.assertEqual(item.quantity, 2)
    def test_inactive_product_cannot_be_added_or_updated(self):
        response = self.add()
        item_id = response.data["data"]["items"][0]["id"]
        Product.objects.filter(pk=self.product.pk).update(is_active=False)
        self.assertEqual(self.add().status_code, 404)
        self.assertEqual(self.client.patch(f"{self.base}items/{item_id}/", {"quantity": 2}).status_code, 400)
        self.assertFalse(self.client.get(self.base).data["data"]["items"][0]["is_active"])
