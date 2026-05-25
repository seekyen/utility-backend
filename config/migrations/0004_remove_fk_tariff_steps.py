from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('config', '0003_chargetariff_watertariff_and_more'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='watertariffstep',
            name='water_tariff',
        ),
        migrations.AddField(
            model_name='watertariffstep',
            name='tariff_code',
            field=models.CharField(max_length=50, default=''),
            preserve_default=False,
        ),
        migrations.RemoveField(
            model_name='chargetariffstep',
            name='charge_tariff',
        ),
        migrations.AddField(
            model_name='chargetariffstep',
            name='tariff_code',
            field=models.CharField(max_length=50, default=''),
            preserve_default=False,
        ),
    ]
