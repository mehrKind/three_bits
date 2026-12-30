from rest_framework.test import APITestCase
from .models import Category, Brand, Attribute, AttributeOption

class CatalogReadTests(APITestCase):
    def test_existing_list_and_detail_contracts(self):
        category = Category.objects.create(name="Computers", slug="computers")
        brand = Brand.objects.create(name="Brand", slug="brand")
        attribute = Attribute.objects.create(category=category, name="Color", slug="color", attribute_type="select")
        AttributeOption.objects.create(attribute=attribute, value="Blue")
        base = "/api/v1/catalog/"
        categories = self.client.get(base + "categories/").data["data"]
        self.assertEqual(categories[0]["id"], category.id)
        self.assertIn("parent_id", categories[0])
        detail = self.client.get(base + f"categories/{category.id}/").data["data"]
        self.assertEqual(detail["attributes"][0]["options"][0]["value"], "Blue")
        self.assertEqual(self.client.get(base + "brands/").data["data"][0]["id"], brand.id)
        self.assertEqual(self.client.get(base + f"brands/{brand.id}/").status_code, 200)
        self.assertEqual(self.client.get(base + "products/").status_code, 200)


class DemoCatalogTests(APITestCase):
    def test_seed_is_repeatable_and_preserves_existing_products(self):
        import io
        import tempfile
        from PIL import Image
        from django.core.management import call_command
        from django.test import override_settings
        from .models import Product
        with tempfile.TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            output = io.StringIO()
            call_command("seed_demo_products", stdout=output)
            self.assertEqual(Product.objects.filter(sku__startswith="TB-DEMO-").count(), 6)
            product = Product.objects.get(sku="TB-DEMO-101")
            self.assertEqual(product.attribute_values.count(), 5)
            self.assertEqual(product.images.count(), 1)
            with product.images.get().image.open("rb") as image:
                Image.open(image).verify()
            product.stock = 2
            product.save(update_fields=["stock"])
            call_command("seed_demo_products", stdout=output)
            self.assertEqual(Product.objects.count(), 6)
            product.refresh_from_db()
            self.assertEqual(product.stock, 2)
            self.assertEqual(product.images.count(), 1)
            response = self.client.get(f"/api/v1/catalog/products/{product.pk}/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.data["data"]["attribute_values"]), 5)
            self.assertEqual(len(response.data["data"]["images"]), 1)


class ProductFilterTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        from .models import Product
        cls.parent = Category.objects.create(name="Parent", slug="filter-parent")
        cls.child = Category.objects.create(name="Child", slug="filter-child", parent=cls.parent)
        cls.other = Category.objects.create(name="Other", slug="filter-other")
        cls.a = Brand.objects.create(name="A", slug="filter-a")
        cls.b = Brand.objects.create(name="B", slug="filter-b")
        cls.products = []
        for index, (category, brand, price, old_price, stock) in enumerate([
            (cls.child, cls.a, 100, 200, 0), (cls.child, cls.b, 300, 400, 5),
            (cls.other, cls.a, 50, None, 8), (cls.other, cls.b, 500, 450, 2),
        ]):
            cls.products.append(Product.objects.create(name=f"Filter product {index}", slug=f"filter-{index}", sku=f"FILTER-{index}", category=category, brand=brand, price=price, old_price=old_price, stock=stock))
        Product.objects.create(name="Inactive", slug="filter-inactive", sku="FILTER-INACTIVE", category=cls.other, price=1, stock=10, is_active=False)
        cls.attribute = Attribute.objects.create(category=cls.child, name="Interface", slug="filter-interface", attribute_type="text")
        from .models import ProductAttributeValue
        ProductAttributeValue.objects.create(product=cls.products[0], attribute=cls.attribute, value="USB-C")

    def listing(self, **params):
        return self.client.get("/api/v1/catalog/products/", params)

    def ids(self, **params):
        response = self.listing(**params)
        self.assertEqual(response.status_code, 200, response.data)
        return [product["id"] for product in response.data["data"]]

    def test_parent_category_includes_descendants_and_singular_alias(self):
        expected = {product.pk for product in self.products[:2]}
        self.assertEqual(set(self.ids(categories=str(self.parent.pk))), expected)
        self.assertEqual(set(self.ids(category=str(self.parent.pk))), expected)

    def test_multi_select_categories_and_brands(self):
        self.assertEqual(len(self.ids(categories=f"{self.parent.pk},{self.other.pk}")), 4)
        self.assertEqual(len(self.ids(brands=f"{self.a.pk},{self.b.pk}")), 4)
        self.assertEqual(self.ids(category=self.parent.pk, brand=self.a.pk), [self.products[0].pk])

    def test_combined_filters_are_applied_before_pagination(self):
        response = self.listing(brands=self.b.pk, min_price=300, max_price=500, in_stock="true", page_size=1, ordering="price")
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["pagination"]["count"], 2)
        self.assertEqual(response.data["pagination"]["total_pages"], 2)
        self.assertEqual(response.data["data"][0]["id"], self.products[1].pk)
        page2 = self.listing(brands=self.b.pk, min_price=300, max_price=500, in_stock="true", page_size=1, ordering="price", page=2)
        self.assertEqual(page2.data["data"][0]["id"], self.products[3].pk)

    def test_availability_and_discount_use_database_values(self):
        self.assertEqual(len(self.ids(in_stock="true")), 3)
        self.assertEqual(len(self.ids(in_stock="false")), 4)
        self.assertEqual(set(self.ids(discounted="true")), {product.pk for product in self.products[:2]})
        self.assertEqual(self.ids(discounted="true", in_stock="true"), [self.products[1].pk])
        self.assertEqual(self.ids(amazing="true", in_stock="true"), [self.products[1].pk])

    def test_price_and_discount_sorting(self):
        self.assertEqual(self.ids(ordering="price"), [self.products[i].pk for i in [2,0,1,3]])
        self.assertEqual(self.ids(ordering="-price"), [self.products[i].pk for i in [3,1,0,2]])
        self.assertEqual(self.ids(ordering="-discount")[:2], [product.pk for product in self.products[:2]])

    def test_search_can_be_combined_with_filters(self):
        self.assertEqual(self.ids(search="FILTER-1", brands=self.b.pk, in_stock="true"), [self.products[1].pk])
        self.assertEqual(self.ids(search="FILTER-1", brands=self.a.pk), [])

    def test_dynamic_attributes_still_work(self):
        self.assertEqual(self.ids(**{f"attribute_{self.attribute.pk}": "USB-C"}), [self.products[0].pk])

    def test_invalid_filters_are_rejected_without_server_errors(self):
        for params in [{"min_price": "NaN"}, {"max_price": "Infinity"}, {"min_price": "-1"}, {"min_price": "500", "max_price": "100"}, {"brands": "bad"}, {"categories": "1,,2"}, {"in_stock": "maybe"}, {"max_price": "1e100"}]:
            with self.subTest(params=params): self.assertEqual(self.listing(**params).status_code, 400)

    def test_empty_results_and_missing_page(self):
        response = self.listing(search="NO-MATCH")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["pagination"]["count"], 0)
        self.assertEqual(response.data["data"], [])
        self.assertEqual(self.listing(page=999).status_code, 404)
