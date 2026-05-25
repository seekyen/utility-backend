from django.db import models


class MainSupply(models.Model):
    code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=255)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = 'main_supply'

    def __str__(self):
        return self.code


class Project(models.Model):
    code = models.CharField(max_length=50, unique=True)
    main_supply = models.CharField(max_length=50)
    description = models.CharField(max_length=255)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = 'project'

    def __str__(self):
        return self.code


class Classification(models.Model):
    code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=255)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = 'classification'

    def __str__(self):
        return self.code


class ChargeType(models.Model):
    code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=255)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = 'charge_type'

    def __str__(self):
        return self.code


class DiscountType(models.Model):
    code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=255)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    capping_sqm = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = 'discount_type'

    def __str__(self):
        return self.code


class TransactionType(models.Model):
    code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=255)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = 'transaction_type'

    def __str__(self):
        return self.code


class WaterTariff(models.Model):
    code = models.CharField(max_length=50, unique=True)
    main_supply = models.CharField(max_length=50)
    project = models.CharField(max_length=50)
    classification = models.CharField(max_length=50)
    vat_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    penalty = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = 'water_tariff'

    def __str__(self):
        return self.code


class WaterTariffStep(models.Model):
    tariff_code = models.CharField(max_length=50)
    min_cbm = models.DecimalField(max_digits=10, decimal_places=2)
    max_cbm = models.DecimalField(max_digits=10, decimal_places=2)
    rate = models.DecimalField(max_digits=10, decimal_places=2)
    is_flat_rate = models.BooleanField(default=False)

    class Meta:
        db_table = 'water_tariff_step'

    def __str__(self):
        return f'{self.tariff_code} | {self.min_cbm}-{self.max_cbm}'


class ChargeTariff(models.Model):
    code = models.CharField(max_length=50, unique=True)
    main_supply = models.CharField(max_length=50)
    project = models.CharField(max_length=50)
    classification = models.CharField(max_length=50)
    charge_type = models.CharField(max_length=50)
    vat_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    penalty = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = 'charge_tariff'

    def __str__(self):
        return self.code


class ChargeTariffStep(models.Model):
    tariff_code = models.CharField(max_length=50)
    min_cbm = models.DecimalField(max_digits=10, decimal_places=2)
    max_cbm = models.DecimalField(max_digits=10, decimal_places=2)
    rate = models.DecimalField(max_digits=10, decimal_places=2)
    is_flat_rate = models.BooleanField(default=False)

    class Meta:
        db_table = 'charge_tariff_step'

    def __str__(self):
        return f'{self.tariff_code} | {self.min_cbm}-{self.max_cbm}'
