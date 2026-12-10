from django.db import migrations


def add_cat_shape_maze_free_pack(apps, schema_editor):
    Product = apps.get_model('store', 'Product')
    FreePack = apps.get_model('store', 'FreePack')
    title = '\u041b\u0430\u0431\u0438\u0440\u0438\u043d\u0442\u044b \u0432 \u0444\u043e\u0440\u043c\u0435 \u043a\u043e\u0448\u0435\u043a'
    product = Product.objects.filter(title=title).first()
    if product:
        FreePack.objects.get_or_create(
            title=title,
            defaults={
                'audience': product.audience,
                'description': product.description,
                'details': product.details,
                'cover': '',
                'pdf': '',
                'is_active': True,
            },
        )


class Migration(migrations.Migration):
    dependencies = [('store', '0012_cat_shape_maze_book')]
    operations = [migrations.RunPython(add_cat_shape_maze_free_pack, migrations.RunPython.noop)]
