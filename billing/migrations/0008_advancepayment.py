from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0007_waterbillcharge'),
    ]

    operations = [
        migrations.CreateModel(
            name='AdvancePayment',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('invoice_no', models.CharField(max_length=50, unique=True)),
                ('customer_info_no', models.CharField(max_length=50)),
                ('amount', models.DecimalField(max_digits=10, decimal_places=2)),
                ('payment_date', models.DateField()),
                ('received_by', models.CharField(max_length=255, blank=True, default='')),
                ('notes', models.TextField(blank=True, default='')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'advance_payment'},
        ),
    ]
