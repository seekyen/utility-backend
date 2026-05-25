from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0002_waterbill_total_after_due'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='billingperiod',
            name='year',
        ),
        migrations.RemoveField(
            model_name='billingperiod',
            name='month',
        ),
        migrations.AddField(
            model_name='billingperiod',
            name='date_start',
            field=models.DateField(default='2026-01-01'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='billingperiod',
            name='date_end',
            field=models.DateField(default='2026-01-31'),
            preserve_default=False,
        ),
    ]
