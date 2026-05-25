from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('customer', '0006_alter_customer_status'),
    ]

    operations = [
        migrations.AddField(
            model_name='customer',
            name='discount_type',
            field=models.CharField(max_length=50, blank=True, default=''),
        ),
        migrations.AddField(
            model_name='customer',
            name='promissory_note',
            field=models.BooleanField(default=False),
        ),
    ]
