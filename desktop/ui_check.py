"""Run explicitly with npm run test:ui. All writes use Django's isolated test DB."""
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from functools import partial
from tempfile import TemporaryDirectory
import subprocess
from pathlib import Path
from django.test import LiveServerTestCase
from accounts.models import User
from catalog.models import Product, Category
from .models import ProductAccount, CounterSale


class RegisterUI(LiveServerTestCase):
    host = '127.0.0.1'

    def test_register(self):
        User.objects.create_user(phone='09120000001', password='integration-only', is_staff=True)
        category = Category.objects.create(name='Accessories', slug='accessories')
        for i in range(4):
            product = Product.objects.create(name=f'Item {i}', sku=str(i), slug=str(i), category=category, stock=5, price=500)
            ProductAccount.objects.create(product=product, partner=i % 3, cost=300, initial_stock=5)
        from addresses.models import Address
        from cart.models import Cart, CartItem
        from rest_framework_simplejwt.tokens import AccessToken
        customer = User.objects.create_user(phone='09120000002')
        address = Address.objects.create(user=customer, title='Home', receiver_name='Customer', phone=customer.phone, province='Tehran', city='Tehran', address='Street', postal_code='1234567890')
        CartItem.objects.create(cart=Cart.objects.create(user=customer), product=product, quantity=1)
        root = Path(__file__).resolve().parents[2] / 'Desktop-app'
        env = dict(os.environ, VITE_API_BASE_URL=self.live_server_url + '/api/v1')
        subprocess.run(['node', 'node_modules/vite/bin/vite.js', 'build', '--outDir', 'artifacts/ui-build'], cwd=root, env=env, check=True)
        shop = root.parents[1] / 'shopmarket'
        class Handler(SimpleHTTPRequestHandler):
            def do_GET(self):
                if self.path.startswith('/product/'):
                    self.path = '/index.html'
                super().do_GET()
        with TemporaryDirectory() as output:
            subprocess.run(['node', 'node_modules/vite/bin/vite.js', 'build', '--outDir', output], cwd=shop, env=env, check=True)
            with ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=output)) as server:
                Thread(target=server.serve_forever, daemon=True).start()
                env['SHOP_TEST_URL'] = f'http://127.0.0.1:{server.server_port}/product/{product.pk}'
                env['SHOP_TEST_TOKEN'] = str(AccessToken.for_user(customer))
                env['SHOP_TEST_ADDRESS'] = str(address.pk)
                try:
                    subprocess.run([str(root / 'node_modules/electron/dist/electron.exe'), 'scripts/smoke.cjs'], cwd=root, env=env, timeout=70, check=True)
                finally:
                    server.shutdown()
        self.assertEqual(CounterSale.objects.count(), 1)
        self.assertEqual(Product.objects.filter(stock=4).count(), 1)
        product.refresh_from_db()
        self.assertEqual(product.stock, 3)
