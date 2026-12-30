"""Add clearly labelled demo products without changing existing catalog records."""
from io import BytesIO
from PIL import Image, ImageDraw
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from catalog.models import Category, Brand, Attribute, Product, ProductAttributeValue, ProductImage


PRODUCTS = [
    ("101", "مودم دوبانده رومیزی (نمونه)", "router", "مودم", "مودم", 2850000, 3200000, 8,
     [("نوع اتصال", "connection", "بی‌سیم و کابل شبکه"), ("باند فرکانسی", "bands", "۲.۴ و ۵ گیگاهرتز"), ("تعداد درگاه شبکه", "ports", "۴ درگاه"), ("تعداد کاربر", "taadd-rbr", "۲۵ کاربر"), ("باتری", "btr", "ندارد")]),
    ("102", "کابل شبکه دو متری (نمونه)", "cable", "کابل", "کابل", 185000, 220000, 35,
     [("نوع کابل", "cable-type", "شبکه"), ("طول", "length", "۲ متر"), ("نوع سوکت", "connector", "RJ45"), ("رنگ", "color", "آبی")]),
    ("103", "شارژر دیواری ۳۰ وات (نمونه)", "charger", "شارژر", "شارژر", 790000, 950000, 20,
     [("توان خروجی", "output", "۳۰ وات"), ("نوع درگاه", "port", "USB-C"), ("تعداد درگاه", "ports", "۱ درگاه"), ("رنگ", "color", "سفید")]),
    ("104", "ماوس بی‌سیم اداری (نمونه)", "mouse", "ماوس", "demo-mice", 620000, None, 15,
     [("نوع اتصال", "connection", "دانگل USB"), ("تعداد کلید", "buttons", "۳ کلید"), ("منبع تغذیه", "power", "یک باتری قلمی"), ("رنگ", "color", "خاکستری")]),
    ("105", "کیبورد سیمی فارسی (نمونه)", "keyboard", "کیبورد", "demo-keyboards", 980000, 1150000, 10,
     [("نوع اتصال", "connection", "USB"), ("چیدمان", "layout", "فارسی و انگلیسی"), ("بخش اعداد", "numpad", "دارد"), ("رنگ", "color", "مشکی")]),
    ("106", "حافظه SSD ظرفیت ۵۱۲ گیگابایت (نمونه)", "ssd", "حافظه ذخیره‌سازی", "demo-storage", 2450000, 2750000, 12,
     [("ظرفیت", "capacity", "۵۱۲ گیگابایت"), ("رابط", "interface", "SATA"), ("فرم فاکتور", "form-factor", "۲.۵ اینچ"), ("نوع حافظه", "storage-type", "SSD")]),
]


def illustration(kind):
    image = Image.new("RGB", (900, 700), "#f5f7fb")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((110, 515, 790, 555), radius=20, fill="#e2e8f0")
    ink, blue = "#243248", "#2563eb"
    if kind == "router":
        for x in [270, 630]:
            draw.rounded_rectangle((x-12, 125, x+12, 365), radius=12, fill=ink)
        draw.rounded_rectangle((210, 310, 690, 520), radius=35, fill=ink)
        draw.rounded_rectangle((235, 333, 665, 460), radius=24, fill="#334764")
        for x in range(290, 610, 55): draw.ellipse((x, 480, x+10, 490), fill="#60a5fa")
    elif kind == "cable":
        draw.arc((245, 200, 655, 550), 10, 340, fill=blue, width=32)
        draw.arc((295, 260, 605, 485), 0, 310, fill="#60a5fa", width=24)
        for x,y in [(240,180),(610,360)]:
            draw.rounded_rectangle((x, y, x+90, y+135), radius=15, fill="#b9d4ef", outline=blue, width=5)
            for offset in range(15,75,12): draw.line((x+offset,y+10,x+offset,y+45),fill="#d6a246",width=5)
    elif kind == "charger":
        for x in [375, 495]: draw.rounded_rectangle((x, 150, x+30, 280), radius=12, fill="#94a3b8")
        draw.rounded_rectangle((300, 245, 600, 530), radius=40, fill="white", outline="#cbd5e1", width=5)
        draw.rounded_rectangle((395, 430, 505, 456), radius=12, fill=ink)
        draw.rounded_rectangle((400, 435, 500, 450), radius=7, fill=blue)
    elif kind == "mouse":
        draw.rounded_rectangle((310, 130, 590, 535), radius=130, fill=ink)
        draw.line((450,140,450,330),fill="#64748b",width=4)
        draw.arc((310,210,590,355),0,180,fill="#64748b",width=4)
        draw.rounded_rectangle((436, 210, 464, 278), radius=12, fill=blue)
    elif kind == "keyboard":
        draw.line((450,160,450,220),fill=ink,width=12)
        draw.rounded_rectangle((145, 225, 755, 515), radius=30, fill=ink)
        for row in range(4):
            for col in range(13):
                x,y=170+col*43,250+row*46
                draw.rounded_rectangle((x,y,x+32,y+33),radius=5,fill="#405370")
        draw.rounded_rectangle((320, 445, 575, 480),radius=6,fill=blue)
    else:
        draw.rounded_rectangle((255, 165, 645, 530), radius=25, fill=ink)
        draw.rounded_rectangle((285, 205, 615, 465), radius=16, fill=blue)
        draw.rounded_rectangle((310, 485, 535, 515),radius=3,fill="#d6a246")
        draw.text((420,325),"SSD",fill="white",stroke_width=1)
    draw.text((35, 35), "THREE BITS / DEMO", fill="#64748b")
    output = BytesIO()
    image.save(output, "PNG", optimize=True)
    return output.getvalue()


class Command(BaseCommand):
    help = "Add six labelled demo products, attributes and illustrations. Existing SKUs are left unchanged."

    @transaction.atomic
    def handle(self, *args, **options):
        parent, _ = Category.objects.get_or_create(slug="جانبی", defaults={"name": "جانبی"})
        brand, _ = Brand.objects.get_or_create(name="سه بیت (نمونه)", defaults={"slug": "three-bits-demo"})
        created = 0
        for code, name, kind, category_name, category_slug, price, old_price, stock, attributes in PRODUCTS:
            sku = f"TB-DEMO-{code}"
            if Product.objects.filter(sku=sku).exists():
                continue
            category, _ = Category.objects.get_or_create(slug=category_slug, defaults={"name": category_name, "parent": parent})
            product = Product.objects.create(
                name=name, sku=sku, model=f"DEMO-{code}", slug=f"three-bits-demo-{code}",
                category=category, brand=brand, price=price, old_price=old_price, stock=stock,
                short_description="کالای نمونه برای آزمایش فروشگاه؛ قیمت، موجودی و مشخصات آزمایشی هستند.",
                description=f"{name} برای بررسی نمایش محصول، ویژگی‌ها و فرایند خرید اضافه شده است. اطلاعات این کالا نمونه است.",
            )
            for index, (label, slug, value) in enumerate(attributes):
                attribute, _ = Attribute.objects.get_or_create(category=category, slug=slug, defaults={"name": label, "attribute_type": "text", "sort_order": index})
                ProductAttributeValue.objects.create(product=product, attribute=attribute, value=value)
            image = ProductImage(product=product, is_primary=True, alt=f"تصویر شماتیک {name}")
            image.image.save(f"{sku.lower()}.png", ContentFile(illustration(kind)), save=True)
            created += 1
        self.stdout.write(f"Created {created} demo products; existing products were preserved.")
