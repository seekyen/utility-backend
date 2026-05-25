from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0010_advancepayment_invoice_no'),
    ]

    operations = [
        migrations.AddField(
            model_name='advancepayment',
            name='source_bill_no',
            field=models.CharField(max_length=50, blank=True, default=''),
        ),
    ]
