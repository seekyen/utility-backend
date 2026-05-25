from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('config', '0001_initial'),
    ]

    operations = [
        migrations.RenameField(
            model_name='discounttype',
            old_name='discount',
            new_name='discount_percent',
        ),
        migrations.RenameField(
            model_name='discounttype',
            old_name='capping',
            new_name='capping_sqm',
        ),
    ]
