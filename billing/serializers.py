from rest_framework import serializers
from .models import BillingPeriod, WaterBill, WaterBillCharge, Payment, AdvancePayment
from config.models import MainSupply, Project, Classification
from customer.models import Customer


class BillingPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = BillingPeriod
        fields = [
            'id', 'code',
            'main_supply', 'project', 'classification',
            'date_start', 'date_end', 'billing_start', 'due_date',
            'created_by', 'is_closed',
        ]
        read_only_fields = ['id', 'code']

    def validate(self, attrs):
        instance = self.instance
        date_start = attrs.get('date_start', getattr(instance, 'date_start', None))
        main_supply = attrs.get('main_supply', getattr(instance, 'main_supply', None))
        project = attrs.get('project', getattr(instance, 'project', None))
        classification = attrs.get('classification', getattr(instance, 'classification', None))

        qs = BillingPeriod.objects.filter(
            main_supply=main_supply,
            project=project,
            classification=classification,
            date_start=date_start,
        )
        if instance:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                {'detail': 'A billing period for this Main Supply, Project, Classification and date already exists.'}
            )
        return attrs


class BillingPeriodReadSerializer(serializers.ModelSerializer):
    main_supply_description = serializers.SerializerMethodField()
    project_description = serializers.SerializerMethodField()
    classification_description = serializers.SerializerMethodField()
    coverage = serializers.SerializerMethodField()
    active_count = serializers.SerializerMethodField()
    pending_installation_count = serializers.SerializerMethodField()
    disconnected_count = serializers.SerializerMethodField()
    total_read = serializers.SerializerMethodField()
    billing_status = serializers.SerializerMethodField()
    bills = serializers.SerializerMethodField()

    def get_main_supply_description(self, obj):
        ms = MainSupply.objects.filter(code=obj.main_supply).first()
        return ms.description if ms else obj.main_supply

    def get_project_description(self, obj):
        proj = Project.objects.filter(code=obj.project).first()
        return proj.description if proj else obj.project

    def get_classification_description(self, obj):
        cls = Classification.objects.filter(code=obj.classification).first()
        return cls.description if cls else obj.classification

    def get_coverage(self, obj):
        return f'{obj.date_start.strftime("%b %d, %Y")} - {obj.date_end.strftime("%b %d, %Y")}'

    def get_active_count(self, obj):
        return Customer.objects.filter(
            main_supply=obj.main_supply,
            project=obj.project,
            classification=obj.classification,
            status='Active'
        ).count()

    def get_pending_installation_count(self, obj):
        return Customer.objects.filter(
            main_supply=obj.main_supply,
            project=obj.project,
            classification=obj.classification,
            status='Pending Installation'
        ).count()

    def get_disconnected_count(self, obj):
        return Customer.objects.filter(
            main_supply=obj.main_supply,
            project=obj.project,
            classification=obj.classification,
            status='Disconnected'
        ).count()

    def get_total_read(self, obj):
        return WaterBill.objects.filter(
            billing_period_code=obj.code,
            present_reading__gt=0
        ).count()

    def get_billing_status(self, obj):
        return 'Closed' if obj.is_closed else 'Open'

    def get_bills(self, obj):
        bills = WaterBill.objects.filter(billing_period_code=obj.code).order_by('customer_info_no')
        return WaterBillSerializer(bills, many=True).data

    class Meta:
        model = BillingPeriod
        fields = [
            'id', 'code',
            'main_supply', 'main_supply_description',
            'project', 'project_description',
            'classification', 'classification_description',
            'billing_start', 'due_date', 'coverage',
            'active_count', 'pending_installation_count', 'disconnected_count',
            'total_read', 'billing_status',
            'bills',
        ]


class WaterBillSerializer(serializers.ModelSerializer):
    class Meta:
        model = WaterBill
        fields = [
            'id', 'bill_no', 'customer_info_no', 'billing_period_code',
            'previous_reading', 'present_reading', 'consumption', 'reading_date',
            'water_charge', 'other_charges', 'vat',
            'arrears_amount',
            'penalty_rate', 'penalty_amount', 'oc_penalty', 'arr_penalty',
            'promissory_amount', 'discount_amount',
            'total_amount_due', 'total_after_due', 'amount_paid', 'balance', 'advance_payment',
            'status', 'due_date', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'bill_no', 'total_after_due', 'amount_paid', 'balance', 'status', 'created_at', 'updated_at']


class WaterBillUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WaterBill
        fields = [
            'previous_reading', 'present_reading', 'consumption', 'reading_date',
            'water_charge', 'other_charges', 'vat',
            'arrears_amount',
            'penalty_rate', 'penalty_amount', 'oc_penalty', 'arr_penalty',
            'promissory_amount', 'discount_amount',
            'total_amount_due',
            'due_date',
        ]


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id', 'invoice_no', 'bill_no', 'customer_info_no',
            'transaction_type', 'transaction',
            'amount', 'payment_date',
            'received_by', 'notes', 'created_at',
        ]
        read_only_fields = ['id', 'customer_info_no', 'created_at']


class PaymentLogSerializer(serializers.ModelSerializer):
    customer_name = serializers.SerializerMethodField()

    def get_customer_name(self, obj):
        if obj.customer_info_no:
            customer = Customer.objects.filter(customer_info_no=obj.customer_info_no).first()
            if customer:
                return f'{customer.first_name} {customer.surname}'
        return None

    class Meta:
        model = Payment
        fields = [
            'id', 'invoice_no', 'bill_no', 'customer_info_no', 'customer_name',
            'transaction_type', 'transaction',
            'amount', 'payment_date',
            'received_by', 'notes', 'created_at',
        ]


class AdvancePaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdvancePayment
        fields = [
            'id', 'invoice_no', 'customer_info_no',
            'source_bill_no', 'applied_to_bill_no',
            'amount', 'payment_date', 'received_by', 'notes', 'created_at',
        ]
        read_only_fields = ['id', 'source_bill_no', 'applied_to_bill_no', 'created_at']


class ItemLedgerSerializer(serializers.ModelSerializer):
    status = serializers.SerializerMethodField()
    water_bill = serializers.SerializerMethodField()

    def get_status(self, obj):
        if obj.applied_to_bill_no:
            return 'Applied'
        return 'Available'

    def _bill_data(self, bill_no):
        if not bill_no:
            return None
        bill = WaterBill.objects.filter(bill_no=bill_no).first()
        if not bill:
            return None
        return {
            'bill_no': bill.bill_no,
            'billing_period_code': bill.billing_period_code,
            'total_amount_due': bill.total_amount_due,
            'total_after_due': bill.total_after_due,
            'amount_paid': bill.amount_paid,
            'balance': bill.balance,
            'status': bill.status,
            'due_date': bill.due_date,
        }

    def get_water_bill(self, obj):
        return {
            'source': self._bill_data(obj.source_bill_no),
            'applied': self._bill_data(obj.applied_to_bill_no),
        }

    class Meta:
        model = AdvancePayment
        fields = [
            'id', 'invoice_no', 'customer_info_no',
            'source_bill_no', 'applied_to_bill_no',
            'amount', 'payment_date', 'received_by', 'notes',
            'status', 'water_bill', 'created_at',
        ]


class CombinedLedgerSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    invoice_no = serializers.CharField()
    entry_type = serializers.CharField()
    bill_no = serializers.CharField()
    source_bill_no = serializers.CharField()
    applied_to_bill_no = serializers.CharField()
    transaction_type = serializers.CharField()
    transaction = serializers.CharField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    payment_date = serializers.DateField()
    received_by = serializers.CharField()
    notes = serializers.CharField()
    status = serializers.CharField()
    water_bill = serializers.DictField(allow_null=True)
    created_at = serializers.DateTimeField()


class ReadingLogSerializer(serializers.ModelSerializer):
    customer_name = serializers.SerializerMethodField()
    meter_no = serializers.SerializerMethodField()
    is_read = serializers.SerializerMethodField()
    billing_period = serializers.SerializerMethodField()
    charges_breakdown = serializers.SerializerMethodField()

    def get_customer_name(self, obj):
        customer = Customer.objects.filter(customer_info_no=obj.customer_info_no).first()
        if customer:
            return f'{customer.first_name} {customer.surname}'
        return None

    def get_meter_no(self, obj):
        from customer.models import CustomerMeter
        meter = CustomerMeter.objects.filter(customer_info_no=obj.customer_info_no, status=True).first()
        return meter.meter_serial_code if meter else None

    def get_is_read(self, obj):
        return obj.reading_date is not None

    def get_billing_period(self, obj):
        period = BillingPeriod.objects.filter(code=obj.billing_period_code).first()
        if not period:
            return None
        return {
            'date_start': period.date_start,
            'date_end': period.date_end,
            'billing_start': period.billing_start,
            'due_date': period.due_date,
        }

    def get_charges_breakdown(self, obj):
        charges = WaterBillCharge.objects.filter(bill_no=obj.bill_no)
        return [
            {
                'charge_type': c.charge_type,
                'description': c.charge_description,
                'amount': c.amount,
                'vat_amount': c.vat_amount,
                'penalty': c.penalty,
                'total': c.total,
            }
            for c in charges
        ]

    class Meta:
        model = WaterBill
        fields = [
            'id', 'bill_no', 'customer_info_no', 'customer_name', 'meter_no',
            'billing_period_code', 'billing_period',
            'previous_reading', 'present_reading', 'consumption', 'reading_date',
            'is_read',
            'water_charge', 'vat',
            'other_charges', 'charges_breakdown',
            'arrears_amount',
            'penalty_amount', 'oc_penalty', 'arr_penalty',
            'promissory_amount', 'discount_amount',
            'total_amount_due', 'total_after_due',
            'amount_paid', 'balance', 'advance_payment',
            'due_date', 'status',
        ]


class BillingHistorySerializer(serializers.ModelSerializer):
    particulars = serializers.SerializerMethodField()
    penalty = serializers.SerializerMethodField()
    or_no = serializers.SerializerMethodField()
    pay_date = serializers.SerializerMethodField()
    charges_breakdown = serializers.SerializerMethodField()
    total_balance = serializers.SerializerMethodField()

    def get_particulars(self, obj):
        period = BillingPeriod.objects.filter(code=obj.billing_period_code).first()
        if period:
            return f'{period.date_start.strftime("%m/%d/%Y")} - {period.date_end.strftime("%m/%d/%Y")}'
        return obj.billing_period_code

    def get_penalty(self, obj):
        return obj.penalty_amount + obj.oc_penalty + obj.arr_penalty

    def get_or_no(self, obj):
        payment = Payment.objects.filter(
            bill_no=obj.bill_no
        ).exclude(transaction_type='ADVANCE').order_by('-payment_date').first()
        return payment.invoice_no if payment else None

    def get_pay_date(self, obj):
        payment = Payment.objects.filter(
            bill_no=obj.bill_no
        ).exclude(transaction_type='ADVANCE').order_by('-payment_date').first()
        return payment.payment_date if payment else None

    def get_charges_breakdown(self, obj):
        charges = WaterBillCharge.objects.filter(bill_no=obj.bill_no)
        return [
            {
                'charge_type': c.charge_type,
                'description': c.charge_description,
                'amount': c.amount,
                'vat_amount': c.vat_amount,
                'penalty': c.penalty,
                'total': c.total,
            }
            for c in charges
        ]

    def get_total_balance(self, obj):
        charges = WaterBillCharge.objects.filter(bill_no=obj.bill_no)
        other_charges_total = sum(c.total for c in charges)
        return obj.total_after_due + other_charges_total - obj.other_charges

    class Meta:
        model = WaterBill
        fields = [
            'bill_no', 'billing_period_code', 'due_date',
            'particulars',
            'previous_reading', 'present_reading', 'consumption',
            'water_charge', 'vat',
            'other_charges',
            'arrears_amount',
            'or_no', 'pay_date',
            'penalty',
            'penalty_amount', 'oc_penalty', 'arr_penalty',
            'charges_breakdown',
            'total_amount_due', 'total_after_due', 'amount_paid', 'balance',
            'total_balance',
            'status',
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['balance_after_due'] = instance.total_after_due
        return data
