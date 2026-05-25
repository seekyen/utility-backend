from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0009_alter_billingperiod_unique_together_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='advancepayment',
            name='invoice_no',
            field=models.CharField(max_length=50, unique=True, default=''),
            preserve_default=False,
        ),
    ]
