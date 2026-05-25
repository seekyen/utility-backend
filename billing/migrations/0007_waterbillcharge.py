from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0006_waterbill_new_fields'),
    ]

    operations = [
        migrations.CreateModel(
            name='WaterBillCharge',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('bill_no', models.CharField(max_length=50)),
                ('charge_type', models.CharField(max_length=50)),
                ('charge_description', models.CharField(max_length=255, blank=True, default='')),
                ('amount', models.DecimalField(max_digits=10, decimal_places=2, default=0)),
                ('vat_amount', models.DecimalField(max_digits=10, decimal_places=2, default=0)),
                ('total', models.DecimalField(max_digits=10, decimal_places=2, default=0)),
            ],
            options={'db_table': 'water_bill_charge'},
        ),
    ]
