from django.db import migrations, models
import catalog.barcodes


def assign_barcodes(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    for product in Product.objects.all().iterator():
        product.barcode = catalog.barcodes.generate_barcode()
        product.save(update_fields=['barcode'])


class Migration(migrations.Migration):
    dependencies = [('catalog', '0001_initial')]
    operations = [
        migrations.AddField(model_name='product', name='barcode', field=models.CharField(max_length=32, null=True, editable=False)),
        migrations.RunPython(assign_barcodes, migrations.RunPython.noop),
        migrations.AlterField(model_name='product', name='barcode', field=models.CharField(max_length=32, unique=True, default=catalog.barcodes.generate_barcode, editable=False, verbose_name='بارکد خودکار')),
    ]
