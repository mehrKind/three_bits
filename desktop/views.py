from collections import defaultdict
from django.contrib.auth import authenticate
from django.db import transaction
from django.db.models import F
from django.utils.text import slugify
from rest_framework import serializers
from rest_framework.exceptions import ValidationError, APIException
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from catalog.models import Product, Category
from cart.serializers import PositiveIntegerField
from orders.models import Order
from orders.services import OrderService
from .models import ProductAccount, CounterSale
import uuid


class Conflict(APIException):
    status_code = 409
    default_detail = 'قیمت یا موجودی تغییر کرده است؛ فاکتور را دوباره بررسی کنید.'


class LoginInput(serializers.Serializer):
    phone = serializers.CharField(max_length=11)
    password = serializers.CharField(max_length=128, trim_whitespace=False)


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'desktop_login'

    def post(self, request):
        data = LoginInput(data=request.data)
        data.is_valid(raise_exception=True)
        user = authenticate(request, **data.validated_data)
        if not user or not user.is_active or not user.is_staff:
            return Response({'message': 'اطلاعات ورود یا دسترسی کارکنان معتبر نیست.'}, status=403)
        token = RefreshToken.for_user(user)
        return Response({'access': str(token.access_token), 'refresh': str(token), 'name': user.first_name or user.phone})


def state_data(request):
    OrderService.expire_due_orders()
    products = []
    for p in Product.objects.filter(is_active=True).select_related('accounting').prefetch_related('images').order_by('-id'):
        a = getattr(p, 'accounting', None)
        images = list(p.images.all())
        image = next((img for img in images if img.is_primary), images[0] if images else None)
        products.append({
            'id': str(p.pk), 'name': p.name, 'barcode': p.barcode,
            'partner': a.partner if a else -1, 'cost': int(a.cost) if a else 0,
            'price': int(p.price), 'stock': p.stock,
            'initialStock': a.initial_stock if a else 0,
            'receivedAt': a.received_at.isoformat() if a else p.created_at.isoformat(),
            'openingBalance': a.opening_balance if a else True,
            'image': request.build_absolute_uri(image.image.url) if image else None,
        })
    sales = [{ 'id': f'POS-{s.pk}', 'createdAt': s.created_at.isoformat(), 'lines': s.lines, 'channel': 'counter' }
             for s in CounterSale.objects.order_by('-created_at')]
    uncovered = 0
    from payments.models import Payment
    simulated = Payment.objects.filter(gateway='mock', status='success').values('order_id')
    for order in Order.objects.exclude(pk__in=simulated).filter(status__in=['paid', 'processing', 'shipped', 'delivered']).prefetch_related('items__accounting'):
        lines = []
        for item in order.items.all():
            account = getattr(item, 'accounting', None)
            if not account:
                uncovered += 1
                continue
            lines.append({'productId': str(item.product_id), 'name': item.product_name,
                          'partner': account.partner, 'cost': int(account.cost),
                          'price': int(item.price), 'quantity': item.quantity})
        if lines:
            sales.append({'id': f'WEB-{order.pk}', 'createdAt': order.created_at.isoformat(), 'lines': lines, 'channel': 'online'})
    sales.sort(key=lambda s: s['createdAt'], reverse=True)
    return {'products': products, 'sales': sales,
            'categories': list(Category.objects.filter(is_active=True).values('id', 'name')),
            'uncoveredOnlineLines': uncovered}


class StateView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response(state_data(request), headers={'Cache-Control': 'private, no-store'})


class LabelView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, pk):
        from django.shortcuts import get_object_or_404
        from catalog.barcodes import barcode_svg
        product = get_object_or_404(Product, pk=pk)
        return Response({'svg': barcode_svg(product.barcode)})


class ProductInput(serializers.Serializer):
    existing_id = PositiveIntegerField(required=False)
    name = serializers.CharField(max_length=200, required=False)
    barcode = serializers.CharField(max_length=100, required=False)
    category = PositiveIntegerField(required=False)
    partner = serializers.IntegerField(min_value=0, max_value=2)
    cost = serializers.DecimalField(max_digits=15, decimal_places=0, min_value=0, max_value=999999999999)
    price = serializers.DecimalField(max_digits=15, decimal_places=0, min_value=0, max_value=999999999999, required=False)
    stock = PositiveIntegerField(required=False)

    def validate(self, attrs):
        if 'existing_id' not in attrs:
            for key in ['name', 'category', 'price', 'stock']:
                if key not in attrs:
                    raise ValidationError({key: 'این فیلد الزامی است.'})
        return attrs


class ProductView(APIView):
    permission_classes = [IsAdminUser]

    @transaction.atomic
    def post(self, request):
        data = ProductInput(data=request.data)
        data.is_valid(raise_exception=True)
        d = data.validated_data
        existing = 'existing_id' in d
        if existing:
            product = Product.objects.select_for_update().filter(pk=d['existing_id'], is_active=True).first()
            if not product or ProductAccount.objects.filter(product=product).exists():
                raise ValidationError('کالا موجود نیست یا قبلاً تخصیص داده شده است.')
        else:
            category = Category.objects.filter(pk=d['category'], is_active=True).first()
            if not category:
                raise ValidationError('دسته‌بندی معتبر نیست.')
            sku = d.get('barcode') or ('SKU-' + uuid.uuid4().hex)
            if Product.objects.filter(sku=sku).exists():
                raise ValidationError('بارکد قبلاً ثبت شده است.')
            product = Product.objects.create(name=d['name'], sku=sku,
                slug=f"{slugify(d['name'], allow_unicode=True)[:180]}-{uuid.uuid4().hex[:12]}",
                category=category, price=d['price'], stock=d['stock'])
        ProductAccount.objects.create(product=product, partner=d['partner'], cost=d['cost'],
            initial_stock=product.stock, opening_balance=existing)
        return Response({'id': str(product.pk)}, status=201)


class SaleLineInput(serializers.Serializer):
    productId = PositiveIntegerField()
    quantity = PositiveIntegerField()
    expectedPrice = serializers.DecimalField(max_digits=15, decimal_places=0, min_value=0)
    discount = serializers.DecimalField(max_digits=15, decimal_places=0, min_value=0, default=0)


class SaleInput(serializers.Serializer):
    request_id = serializers.UUIDField()
    lines = SaleLineInput(many=True, allow_empty=False, max_length=500)


class SaleView(APIView):
    permission_classes = [IsAdminUser]

    @transaction.atomic
    def post(self, request):
        data = SaleInput(data=request.data)
        data.is_valid(raise_exception=True)
        d = data.validated_data
        normalized = sorted([{'productId': l['productId'], 'quantity': l['quantity'], 'expectedPrice': str(l['expectedPrice']), 'discount': str(l['discount'])} for l in d['lines']], key=lambda l: l['productId'])
        # Serialize submissions per cashier, including retries with the same request key.
        type(request.user).objects.select_for_update().get(pk=request.user.pk)
        prior = CounterSale.objects.filter(request_id=d['request_id']).first()
        if prior:
            if prior.cashier_id != request.user.pk or prior.payload != normalized:
                raise Conflict('شناسه درخواست قبلاً برای فاکتور دیگری استفاده شده است.')
            return Response({'id': prior.pk})
        amounts = defaultdict(int)
        prices = {}
        discounts = {}
        for line in d['lines']:
            amounts[line['productId']] += line['quantity']
            if line['productId'] in prices and prices[line['productId']] != line['expectedPrice']:
                raise ValidationError('قیمت‌های تکراری نامعتبر هستند.')
            prices[line['productId']] = line['expectedPrice']
            if line['discount'] > line['expectedPrice']:
                raise ValidationError('تخفیف هر واحد نمی‌تواند بیشتر از قیمت فروش باشد.')
            if line['productId'] in discounts and discounts[line['productId']] != line['discount']:
                raise ValidationError('تخفیف ردیف‌های تکراری یکسان نیست.')
            discounts[line['productId']] = line['discount']
        products = list(Product.objects.select_for_update().filter(pk__in=amounts).order_by('pk'))
        if len(products) != len(amounts):
            raise ValidationError('کالا پیدا نشد.')
        lines = []
        for p in products:
            account = ProductAccount.objects.filter(product=p).first()
            quantity = amounts[p.pk]
            if not account:
                raise ValidationError('ابتدا صاحب کالا و قیمت خرید را ثبت کنید.')
            if not p.is_active or p.price != prices[p.pk] or p.stock < quantity:
                raise Conflict()
            # Conditional decrement also prevents negative stock on SQLite.
            changed = Product.objects.filter(pk=p.pk, stock__gte=quantity, price=prices[p.pk], is_active=True).update(stock=F('stock') - quantity)
            if not changed:
                raise Conflict()
            lines.append({'productId': str(p.pk), 'name': p.name, 'partner': account.partner,
                          'cost': int(account.cost), 'listPrice': int(p.price), 'discount': int(discounts[p.pk]), 'price': int(p.price - discounts[p.pk]), 'barcode': p.barcode, 'quantity': quantity})
        sale = CounterSale.objects.create(request_id=d['request_id'], cashier=request.user, payload=normalized, lines=lines)
        return Response({'id': sale.pk}, status=201)
