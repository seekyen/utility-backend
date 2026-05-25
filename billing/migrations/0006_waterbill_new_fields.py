from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0005_update_payment_fields'),
    ]

    operations = [
        migrations.AddField(
            model_name='waterbill',
            name='oc_penalty',
            field=models.DecimalField(max_digits=10, decimal_places=2, default=0),
        ),
        migrations.AddField(
            model_name='waterbill',
            name='arr_penalty',
            field=models.DecimalField(max_digits=10, decimal_places=2, default=0),
        ),
        migrations.AddField(
            model_name='waterbill',
            name='promissory_amount',
            field=models.DecimalField(max_digits=10, decimal_places=2, default=0),
        ),
        migrations.AddField(
            model_name='waterbill',
            name='discount_amount',
            field=models.DecimalField(max_digits=10, decimal_places=2, default=0),
        ),
    ]
