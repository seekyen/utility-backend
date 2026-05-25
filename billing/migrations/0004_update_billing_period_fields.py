from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0003_update_billing_period'),
    ]

    operations = [
        migrations.AddField(
            model_name='billingperiod',
            name='main_supply',
            field=models.CharField(max_length=50, default=''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='billingperiod',
            name='project',
            field=models.CharField(max_length=50, default=''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='billingperiod',
            name='classification',
            field=models.CharField(max_length=50, default=''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='billingperiod',
            name='billing_start',
            field=models.DateField(default='2026-01-01'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='billingperiod',
            name='created_by',
            field=models.CharField(max_length=100, blank=True, default=''),
        ),
    ]
