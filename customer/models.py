from django.db import models


class Customer(models.Model):
    customer_info_no = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100)
    surname = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, default='')
    mobile_no = models.CharField(max_length=20, blank=True, default='')
    landline = models.CharField(max_length=20, blank=True, default='')
    email = models.EmailField(blank=True, default='')
    main_supply = models.CharField(max_length=50)
    project = models.CharField(max_length=50)
    classification = models.CharField(max_length=50)
    tariff_id = models.CharField(max_length=50)
    block = models.CharField(max_length=50, blank=True, default='')
    lot = models.CharField(max_length=50, blank=True, default='')
    extension = models.CharField(max_length=50, blank=True, default='')
    note = models.TextField(blank=True, default='')
    ACTIVE = 'Active'
    DISCONNECTED = 'Disconnected'
    PENDING_INSTALLATION = 'Pending Installation'

    STATUS_CHOICES = [
        (ACTIVE, 'Active'),
        (DISCONNECTED, 'Disconnected'),
        (PENDING_INSTALLATION, 'Pending Installation'),
    ]

    discount_type = models.CharField(max_length=50, blank=True, default='')
    promissory_note = models.BooleanField(default=False)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=PENDING_INSTALLATION)

    class Meta:
        db_table = 'customer'

    def __str__(self):
        return f'{self.customer_info_no} - {self.surname}, {self.first_name}'


class CustomerMeter(models.Model):
    customer_info_no = models.CharField(max_length=50)
    meter_brand = models.CharField(max_length=100, blank=True, default='')
    meter_serial_code = models.CharField(max_length=100, blank=True, default='')
    installation_date = models.DateField(null=True, blank=True)
    installed_by = models.CharField(max_length=100, blank=True, default='')
    activated_date = models.DateField(null=True, blank=True)
    activated_by = models.CharField(max_length=100, blank=True, default='')
    status = models.BooleanField(default=True)

    class Meta:
        db_table = 'customer_meter'

    def __str__(self):
        return f'{self.customer_info_no} - {self.meter_serial_code}'
