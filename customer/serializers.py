from rest_framework import serializers
from django.db import models
from .models import Customer, CustomerMeter
from config.models import MainSupply, Project, Classification, WaterTariff, DiscountType


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            'id', 'customer_info_no', 'first_name', 'surname', 'middle_name',
            'mobile_no', 'landline', 'email',
            'main_supply', 'project', 'classification', 'tariff_id',
            'block', 'lot', 'extension', 'note',
            'discount_type', 'promissory_note', 'status',
        ]
        read_only_fields = ['id', 'customer_info_no']


class CustomerReadSerializer(serializers.ModelSerializer):
    main_supply_description = serializers.SerializerMethodField()
    project_description = serializers.SerializerMethodField()
    classification_description = serializers.SerializerMethodField()
    tariff_description = serializers.SerializerMethodField()
    discount_description = serializers.SerializerMethodField()
    meter_no = serializers.SerializerMethodField()

    def get_main_supply_description(self, obj):
        ms = MainSupply.objects.filter(code=obj.main_supply).first()
        return ms.description if ms else None

    def get_project_description(self, obj):
        proj = Project.objects.filter(code=obj.project).first()
        return proj.description if proj else None

    def get_classification_description(self, obj):
        cls = Classification.objects.filter(code=obj.classification).first()
        return cls.description if cls else None

    def get_tariff_description(self, obj):
        tariff = WaterTariff.objects.filter(code=obj.tariff_id).first()
        return tariff.code if tariff else None

    def get_discount_description(self, obj):
        if not obj.discount_type:
            return 'NONE'
        discount = DiscountType.objects.filter(code=obj.discount_type).first()
        return discount.description if discount else 'NONE'

    def get_meter_no(self, obj):
        meter = CustomerMeter.objects.filter(customer_info_no=obj.customer_info_no, status=True).first()
        return meter.meter_serial_code if meter else None

    class Meta:
        model = Customer
        fields = [
            'id', 'customer_info_no', 'first_name', 'surname', 'middle_name',
            'mobile_no', 'landline', 'email',
            'main_supply', 'main_supply_description',
            'project', 'project_description',
            'classification', 'classification_description',
            'tariff_id', 'tariff_description',
            'block', 'lot', 'extension', 'note',
            'discount_type', 'discount_description', 'promissory_note',
            'meter_no', 'status',
        ]


class CustomerUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            'first_name', 'surname', 'middle_name',
            'mobile_no', 'landline', 'email',
            'main_supply', 'project', 'classification', 'tariff_id',
            'block', 'lot', 'extension', 'note',
            'discount_type', 'promissory_note', 'status',
        ]


class CustomerBillingSerializer(serializers.ModelSerializer):
    main_supply_description = serializers.SerializerMethodField()
    project_description = serializers.SerializerMethodField()
    classification_description = serializers.SerializerMethodField()
    discount_description = serializers.SerializerMethodField()
    meter_no = serializers.SerializerMethodField()
    current_bill = serializers.SerializerMethodField()
    available_advance = serializers.SerializerMethodField()

    def get_available_advance(self, obj):
        from billing.models import AdvancePayment
        from django.db import models as django_models
        from decimal import Decimal
        total = AdvancePayment.objects.filter(
            customer_info_no=obj.customer_info_no,
            applied_to_bill_no=''
        ).aggregate(total=django_models.Sum('amount'))['total'] or Decimal('0')
        return total

    def get_main_supply_description(self, obj):
        ms = MainSupply.objects.filter(code=obj.main_supply).first()
        return ms.description if ms else None

    def get_project_description(self, obj):
        proj = Project.objects.filter(code=obj.project).first()
        return proj.description if proj else None

    def get_classification_description(self, obj):
        cls = Classification.objects.filter(code=obj.classification).first()
        return cls.description if cls else None

    def get_discount_description(self, obj):
        if not obj.discount_type:
            return 'NONE'
        discount = DiscountType.objects.filter(code=obj.discount_type).first()
        return discount.description if discount else 'NONE'

    def get_meter_no(self, obj):
        meter = CustomerMeter.objects.filter(customer_info_no=obj.customer_info_no, status=True).first()
        return meter.meter_serial_code if meter else None

    def get_current_bill(self, obj):
        from billing.models import WaterBill, WaterBillCharge, BillingPeriod
        bill = WaterBill.objects.filter(
            customer_info_no=obj.customer_info_no,
            status__in=[WaterBill.Status.UNPAID, WaterBill.Status.PARTIAL, WaterBill.Status.OVERDUE]
        ).order_by('-created_at').first()
        if not bill:
            bill = WaterBill.objects.filter(
                customer_info_no=obj.customer_info_no
            ).order_by('-created_at').first()
        if not bill:
            return None
        charges = WaterBillCharge.objects.filter(bill_no=bill.bill_no)
        if not charges.exists():
            from billing.utils import compute_bill_charges
            compute_bill_charges(bill)
            bill.refresh_from_db()
            charges = WaterBillCharge.objects.filter(bill_no=bill.bill_no)

        from billing.models import AdvancePayment
        from decimal import Decimal
        if bill.status == WaterBill.Status.PAID:
            total_advance = Decimal('0')
        else:
            total_advance = AdvancePayment.objects.filter(
                customer_info_no=obj.customer_info_no,
                applied_to_bill_no=''
            ).aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
            if bill.advance_payment != total_advance:
                bill.advance_payment = total_advance
                bill.update_payment_status()
                bill.refresh_from_db()

        from config.models import WaterTariff
        from customer.models import Customer as CustomerModel
        customer = CustomerModel.objects.filter(customer_info_no=obj.customer_info_no).first()
        water_tariff = WaterTariff.objects.filter(
            main_supply=customer.main_supply,
            project=customer.project,
            classification=customer.classification,
        ).first() if customer else None
        vat_rate = water_tariff.vat_rate if water_tariff else 0

        period = BillingPeriod.objects.filter(code=bill.billing_period_code).first()
        return {
            'id': bill.id,
            'bill_no': bill.bill_no,
            'status': bill.status,
            'billing_date': period.billing_start if period else None,
            'billing_period_code': bill.billing_period_code,
            'billing_period': {
                'date_start': period.date_start if period else None,
                'date_end': period.date_end if period else None,
                'billing_start': period.billing_start if period else None,
                'due_date': period.due_date if period else None,
            } if period else None,
            'previous_reading': bill.previous_reading,
            'present_reading': bill.present_reading,
            'consumption': bill.consumption,
            'reading_date': bill.reading_date,
            'billing_summary': {
                'water_charge': bill.water_charge,
                'vat_rate': vat_rate,
                'vat': bill.vat,
                'subtotal': bill.water_charge + bill.vat,
            },
            'other_charges': bill.other_charges,
            'other_charges_breakdown': [
                {
                    'charge_type': c.charge_type,
                    'charge_description': c.charge_description,
                    'amount': c.amount,
                    'vat_amount': c.vat_amount,
                    'penalty': c.penalty,
                    'subtotal': c.amount + c.vat_amount,
                }
                for c in charges
            ],
            'penalties': {
                'wb_penalty': bill.penalty_amount,
                'oc_penalty': bill.oc_penalty,
                'arr_penalty': bill.arr_penalty,
            },
            'due_date': bill.due_date,
            'miscellaneous': {
                'arrears': bill.arrears_amount,
                'promissory': bill.promissory_amount,
                'discount': bill.discount_amount,
                'advances': total_advance,
                'payment': bill.amount_paid,
            },
            'total_amount_due': bill.total_amount_due,
            'total_after_due': bill.total_after_due,
            'balance': bill.balance,
        }

    class Meta:
        model = Customer
        fields = [
            'id', 'customer_info_no', 'first_name', 'surname', 'middle_name',
            'mobile_no', 'landline', 'email',
            'main_supply', 'main_supply_description',
            'project', 'project_description',
            'classification', 'classification_description',
            'block', 'lot', 'extension',
            'discount_type', 'discount_description', 'promissory_note',
            'meter_no', 'status', 'available_advance', 'current_bill',
        ]


class CustomerMeterSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerMeter
        fields = [
            'id', 'customer_info_no', 'meter_brand', 'meter_serial_code',
            'installation_date', 'installed_by', 'activated_date', 'activated_by',
            'status',
        ]
        read_only_fields = ['id']
