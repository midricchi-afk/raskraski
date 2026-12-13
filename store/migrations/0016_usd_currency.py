from django.db import migrations, models


def set_products_to_usd(apps, schema_editor):
    Product = apps.get_model('store', 'Product')
    Product.objects.all().update(currency='USD')


class Migration(migrations.Migration):

    dependencies = [
        ('store', '0015_admin_header_banner'),
    ]

    operations = [
        migrations.AlterField(
            model_name='product',
            name='currency',
            field=models.CharField(
                choices=[('EUR', 'Евро (EUR)'), ('USD', 'Доллар США (USD)')],
                default='USD',
                max_length=3,
                verbose_name='Валюта цены',
            ),
        ),
        migrations.RunPython(set_products_to_usd, migrations.RunPython.noop),
    ]
