from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0011_advancepayment_source_bill_no'),
    ]

    operations = [
        migrations.AddField(
            model_name='advancepayment',
            name='applied_to_bill_no',
            field=models.CharField(max_length=50, blank=True, default=''),
        ),
    ]
