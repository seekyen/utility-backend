from django.db import models


class BillingPeriod(models.Model):
    code = models.CharField(max_length=50, unique=True)
    main_supply = models.CharField(max_length=50)
    project = models.CharField(max_length=50)
    classification = models.CharField(max_length=50)
    date_start = models.DateField()
    date_end = models.DateField()
    billing_start = models.DateField()
    due_date = models.DateField()
    created_by = models.CharField(max_length=100, blank=True, default='')
    is_closed = models.BooleanField(default=False)

    class Meta:
        db_table = 'billing_period'

    def __str__(self):
        return f'{self.code} ({self.date_start} - {self.date_end})'


class WaterBill(models.Model):
    class Status(models.TextChoices):
        UNPAID = 'UNPAID', 'Unpaid'
        PARTIAL = 'PARTIAL', 'Partial'
        PAID = 'PAID', 'Paid'
        OVERDUE = 'OVERDUE', 'Overdue'

    bill_no = models.CharField(max_length=50, unique=True)
    customer_info_no = models.CharField(max_length=50)
    billing_period_code = models.CharField(max_length=50)

    previous_reading = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    present_reading = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    consumption = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reading_date = models.DateField(null=True, blank=True)

    water_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    other_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    vat = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    arrears_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    penalty_rate = models.DecimalField(max_digits=5, decimal_places=2, default=10)
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    oc_penalty = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    arr_penalty = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    promissory_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    total_amount_due = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_after_due = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    advance_payment = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    status = models.CharField(max_length=10, choices=Status.choices, default=Status.UNPAID)
    due_date = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'water_bill'
        unique_together = ('customer_info_no', 'billing_period_code')

    def __str__(self):
        return f'{self.bill_no} - {self.customer_info_no}'

    def save(self, *args, **kwargs):
        from decimal import Decimal
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            total_advance = AdvancePayment.objects.filter(
                customer_info_no=self.customer_info_no,
                applied_to_bill_no=''
            ).aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
            if total_advance > 0:
                WaterBill.objects.filter(pk=self.pk).update(advance_payment=total_advance)

    def _consume_advances_fifo(self, amount_needed):
        from decimal import Decimal
        advances = AdvancePayment.objects.filter(
            customer_info_no=self.customer_info_no,
            applied_to_bill_no=''
        ).order_by('payment_date', 'created_at')

        remaining = Decimal(str(amount_needed))
        for adv in advances:
            if remaining <= 0:
                break
            if adv.amount <= remaining:
                AdvancePayment.objects.filter(pk=adv.pk).update(applied_to_bill_no=self.bill_no)
                remaining -= adv.amount
            else:
                leftover = adv.amount - remaining
                AdvancePayment.objects.filter(pk=adv.pk).update(applied_to_bill_no=self.bill_no)
                rem_invoice = f'REM-{adv.invoice_no}'
                if not AdvancePayment.objects.filter(invoice_no=rem_invoice).exists():
                    AdvancePayment.objects.create(
                        invoice_no=rem_invoice,
                        customer_info_no=self.customer_info_no,
                        source_bill_no=self.bill_no,
                        amount=leftover,
                        payment_date=adv.payment_date,
                        notes=f'Remaining from {adv.invoice_no}',
                    )
                remaining = Decimal('0')

    def update_payment_status(self, payment_invoice_no=None):
        from datetime import date
        from decimal import Decimal
        payments = Payment.objects.filter(bill_no=self.bill_no).exclude(transaction_type='ADVANCE')
        total_paid = sum(p.amount for p in payments)
        advance = self.advance_payment or Decimal('0')
        self.amount_paid = total_paid
        self.total_after_due = self.total_amount_due + self.penalty_amount

        total_deducted = total_paid + advance
        if self.total_amount_due > 0 and total_deducted >= self.total_amount_due:
            self.status = self.Status.PAID
            change = total_deducted - self.total_amount_due
            self.balance = -change if change > 0 else Decimal('0')

            # Always consume all unapplied advances FIFO when bill is paid
            if advance > 0:
                self._consume_advances_fifo(advance)

            # Create one CHG advance for total change (payment overpay + advance remainder)
            if change > 0:
                adv_invoice = f'CHG-{payment_invoice_no or self.bill_no}'
                if not AdvancePayment.objects.filter(invoice_no=adv_invoice).exists():
                    AdvancePayment.objects.create(
                        invoice_no=adv_invoice,
                        customer_info_no=self.customer_info_no,
                        source_bill_no=self.bill_no,
                        amount=change,
                        payment_date=date.today(),
                        notes=f'Change from bill {self.bill_no}',
                    )

            self.advance_payment = Decimal('0')
        elif total_deducted > 0:
            self.status = self.Status.PARTIAL
            self.balance = self.total_amount_due - total_deducted
        elif self.due_date and date.today() > self.due_date:
            self.status = self.Status.OVERDUE
            self.balance = self.total_amount_due
        else:
            self.status = self.Status.UNPAID
            self.balance = self.total_amount_due

        self.save()


class WaterBillCharge(models.Model):
    bill_no = models.CharField(max_length=50)
    charge_type = models.CharField(max_length=50)
    charge_description = models.CharField(max_length=255, blank=True, default='')
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    vat_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    penalty = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        db_table = 'water_bill_charge'

    def __str__(self):
        return f'{self.bill_no} - {self.charge_type}'


class Payment(models.Model):
    invoice_no = models.CharField(max_length=50, unique=True)
    bill_no = models.CharField(max_length=50, blank=True, default='')
    customer_info_no = models.CharField(max_length=50, blank=True, default='')
    transaction_type = models.CharField(max_length=50, blank=True, default='')
    transaction = models.CharField(max_length=50, blank=True, default='')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField()
    received_by = models.CharField(max_length=255, blank=True, default='')
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payment'

    def __str__(self):
        return f'{self.bill_no} - {self.amount}'

    def save(self, *args, **kwargs):
        if not self.customer_info_no and self.bill_no:
            bill = WaterBill.objects.filter(bill_no=self.bill_no).first()
            if bill:
                self.customer_info_no = bill.customer_info_no
        super().save(*args, **kwargs)
        if self.transaction_type == 'ADVANCE':
            return
        bill = WaterBill.objects.filter(bill_no=self.bill_no).first()
        if bill:
            bill.refresh_from_db()
            bill.update_payment_status(payment_invoice_no=self.invoice_no)


class AdvancePayment(models.Model):
    invoice_no = models.CharField(max_length=50, unique=True)
    customer_info_no = models.CharField(max_length=50)
    source_bill_no = models.CharField(max_length=50, blank=True, default='')
    applied_to_bill_no = models.CharField(max_length=50, blank=True, default='')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField()
    received_by = models.CharField(max_length=255, blank=True, default='')
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'advance_payment'

    def __str__(self):
        return f'{self.customer_info_no} - {self.amount}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Log manually posted advances into the payment table
        if not self.source_bill_no:
            bill = WaterBill.objects.filter(
                customer_info_no=self.customer_info_no,
                status__in=[WaterBill.Status.UNPAID, WaterBill.Status.PARTIAL, WaterBill.Status.OVERDUE]
            ).order_by('-created_at').first()
            if not Payment.objects.filter(invoice_no=self.invoice_no).exists():
                Payment.objects.create(
                    invoice_no=self.invoice_no,
                    bill_no=bill.bill_no if bill else '',
                    transaction_type='ADVANCE',
                    amount=self.amount,
                    payment_date=self.payment_date,
                    received_by=self.received_by,
                    notes=self.notes or f'Advance payment',
                )
        bill = WaterBill.objects.filter(
            customer_info_no=self.customer_info_no,
            status__in=[WaterBill.Status.UNPAID, WaterBill.Status.PARTIAL, WaterBill.Status.OVERDUE]
        ).order_by('-created_at').first()
        if bill:
            total_advance = AdvancePayment.objects.filter(
                customer_info_no=self.customer_info_no,
                applied_to_bill_no=''
            ).aggregate(total=models.Sum('amount'))['total'] or 0
            WaterBill.objects.filter(pk=bill.pk).update(advance_payment=total_advance)
