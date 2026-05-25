from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0004_update_billing_period_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='payment',
            name='invoice_no',
            field=models.CharField(max_length=50, unique=True, default=''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='payment',
            name='transaction_type',
            field=models.CharField(max_length=50, blank=True, default=''),
        ),
        migrations.AddField(
            model_name='payment',
            name='transaction',
            field=models.CharField(max_length=50, blank=True, default=''),
        ),
        migrations.RemoveField(
            model_name='payment',
            name='payment_method',
        ),
        migrations.RemoveField(
            model_name='payment',
            name='reference_no',
        ),
    ]
