from datetime import date
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import BillingPeriod, WaterBill, Payment, AdvancePayment
from .serializers import (
    BillingPeriodSerializer, BillingPeriodReadSerializer,
    WaterBillSerializer, WaterBillUpdateSerializer, PaymentSerializer, PaymentLogSerializer, AdvancePaymentSerializer, ItemLedgerSerializer, BillingHistorySerializer, CombinedLedgerSerializer, ReadingLogSerializer,
)
from .utils import generate_billing_period_code, generate_bill_no, generate_invoice_no, compute_bill_charges


class BillingPeriodViewSet(viewsets.ModelViewSet):
    queryset = BillingPeriod.objects.all().order_by('-date_start')

    def get_serializer_class(self):
        if self.action in ('list', 'retrieve'):
            return BillingPeriodReadSerializer
        return BillingPeriodSerializer

    def perform_create(self, serializer):
        from customer.models import Customer
        from config.models import WaterTariff

        date_start = serializer.validated_data['date_start']
        main_supply = serializer.validated_data['main_supply']
        project = serializer.validated_data['project']
        classification = serializer.validated_data['classification']
        period = serializer.save(code=generate_billing_period_code(date_start, main_supply, project, classification))

        customers = Customer.objects.filter(
            main_supply=period.main_supply,
            project=period.project,
            classification=period.classification,
        )

        period_tariff = WaterTariff.objects.filter(
            main_supply=period.main_supply,
            project=period.project,
        ).first()
        vat_rate = period_tariff.vat_rate if period_tariff else 0
        penalty_rate = period_tariff.penalty if period_tariff else 10

        for customer in customers:
            if WaterBill.objects.filter(
                customer_info_no=customer.customer_info_no,
                billing_period_code=period.code
            ).exists():
                continue

            from decimal import Decimal
            last_bill = WaterBill.objects.filter(
                customer_info_no=customer.customer_info_no
            ).order_by('-created_at').first()
            previous_reading = last_bill.present_reading if last_bill else 0
            arrears = Decimal('0')
            if last_bill and last_bill.status in [
                WaterBill.Status.UNPAID, WaterBill.Status.PARTIAL, WaterBill.Status.OVERDUE
            ]:
                arrears = last_bill.total_after_due - last_bill.amount_paid

            WaterBill.objects.create(
                bill_no=generate_bill_no(WaterBill),
                customer_info_no=customer.customer_info_no,
                billing_period_code=period.code,
                previous_reading=previous_reading,
                arrears_amount=arrears,
                penalty_rate=penalty_rate,
                vat=vat_rate,
                due_date=period.due_date,
            )


class WaterBillViewSet(viewsets.ModelViewSet):
    queryset = WaterBill.objects.all().order_by('-created_at')

    def get_serializer_class(self):
        if self.action in ('update', 'partial_update'):
            return WaterBillUpdateSerializer
        return WaterBillSerializer

    def perform_create(self, serializer):
        serializer.save(bill_no=generate_bill_no(WaterBill))

    def perform_update(self, serializer):
        bill = serializer.save()
        bill.refresh_from_db()
        compute_bill_charges(bill)

    def destroy(self, request, *args, **kwargs):
        return Response({'detail': 'Billing records cannot be deleted.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    @action(detail=True, methods=['post'], url_path='apply-advances')
    def apply_advances(self, request, pk=None):
        from decimal import Decimal
        from billing.models import AdvancePayment
        from django.db import models as django_models
        bill = self.get_object()
        total_advance = AdvancePayment.objects.filter(
            customer_info_no=bill.customer_info_no,
            applied_to_bill_no=''
        ).aggregate(total=django_models.Sum('amount'))['total'] or Decimal('0')
        WaterBill.objects.filter(pk=bill.pk).update(advance_payment=total_advance)
        bill.refresh_from_db()
        bill.update_payment_status()
        bill.refresh_from_db()
        serializer = WaterBillSerializer(bill)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='recompute')
    def recompute(self, request, pk=None):
        bill = self.get_object()
        compute_bill_charges(bill)
        bill.refresh_from_db()
        serializer = WaterBillSerializer(bill)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'], url_path='mark-overdue')
    def mark_overdue(self, request):
        today = date.today()
        updated = WaterBill.objects.filter(
            due_date__lt=today,
            status__in=[WaterBill.Status.UNPAID, WaterBill.Status.PARTIAL]
        )
        count = updated.count()
        updated.update(status=WaterBill.Status.OVERDUE)
        return Response({'detail': f'{count} bill(s) marked as overdue.'}, status=status.HTTP_200_OK)


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all().order_by('-created_at')
    serializer_class = PaymentSerializer

    def destroy(self, request, *args, **kwargs):
        return Response({'detail': 'Payment records cannot be deleted.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


class PaymentLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentLogSerializer

    def get_queryset(self):
        qs = Payment.objects.all().order_by('-payment_date', '-created_at')
        customer_info_no = self.request.query_params.get('customer_info_no')
        bill_no = self.request.query_params.get('bill_no')
        if customer_info_no:
            qs = qs.filter(customer_info_no=customer_info_no)
        if bill_no:
            qs = qs.filter(bill_no=bill_no)
        return qs


class AdvancePaymentViewSet(viewsets.ModelViewSet):
    queryset = AdvancePayment.objects.all().order_by('-created_at')
    serializer_class = AdvancePaymentSerializer

    def destroy(self, request, *args, **kwargs):
        return Response({'detail': 'Advance payment records cannot be deleted.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


class ItemLedgerViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ItemLedgerSerializer

    def get_queryset(self):
        qs = AdvancePayment.objects.all().order_by('-payment_date', '-created_at')
        customer_info_no = self.request.query_params.get('customer_info_no')
        if customer_info_no:
            qs = qs.filter(customer_info_no=customer_info_no)
        return qs


class CombinedLedgerViewSet(viewsets.ViewSet):
    def _bill_detail(self, bill_no):
        if not bill_no:
            return None
        from .models import WaterBillCharge
        bill = WaterBill.objects.filter(bill_no=bill_no).first()
        if not bill:
            return None
        charges = WaterBillCharge.objects.filter(bill_no=bill_no)
        return {
            'bill_no': bill.bill_no,
            'billing_period_code': bill.billing_period_code,
            'previous_reading': bill.previous_reading,
            'present_reading': bill.present_reading,
            'consumption': bill.consumption,
            'water_charge': bill.water_charge,
            'vat': bill.vat,
            'other_charges': bill.other_charges,
            'arrears_amount': bill.arrears_amount,
            'penalty_amount': bill.penalty_amount,
            'oc_penalty': bill.oc_penalty,
            'arr_penalty': bill.arr_penalty,
            'total_amount_due': bill.total_amount_due,
            'total_after_due': bill.total_after_due,
            'amount_paid': bill.amount_paid,
            'balance': bill.balance,
            'due_date': bill.due_date,
            'status': bill.status,
            'charges_breakdown': [
                {
                    'charge_type': c.charge_type,
                    'description': c.charge_description,
                    'amount': c.amount,
                    'vat_amount': c.vat_amount,
                    'penalty': c.penalty,
                    'total': c.total,
                }
                for c in charges
            ],
        }

    def list(self, request):
        customer_info_no = request.query_params.get('customer_info_no')
        entries = []

        payments = Payment.objects.all().order_by('-payment_date', '-created_at')
        if customer_info_no:
            payments = payments.filter(customer_info_no=customer_info_no)

        for p in payments:
            applied_to = ''
            if p.transaction_type == 'ADVANCE':
                adv = AdvancePayment.objects.filter(invoice_no=p.invoice_no).first()
                applied_to = adv.applied_to_bill_no if adv else ''
                adv_status = 'Applied' if applied_to else 'Available'
            else:
                adv_status = ''

            entries.append({
                'id': p.id,
                'invoice_no': p.invoice_no,
                'entry_type': 'ADVANCE' if p.transaction_type == 'ADVANCE' else 'PAYMENT',
                'bill_no': p.bill_no,
                'source_bill_no': '',
                'applied_to_bill_no': applied_to,
                'transaction_type': p.transaction_type,
                'transaction': p.transaction,
                'amount': p.amount,
                'payment_date': p.payment_date,
                'received_by': p.received_by,
                'notes': p.notes,
                'status': adv_status,
                'water_bill': self._bill_detail(applied_to or p.bill_no),
                'created_at': p.created_at,
            })

        advances = AdvancePayment.objects.filter(source_bill_no__gt='').order_by('-payment_date', '-created_at')
        if customer_info_no:
            advances = advances.filter(customer_info_no=customer_info_no)

        for adv in advances:
            entries.append({
                'id': adv.id,
                'invoice_no': adv.invoice_no,
                'entry_type': 'ADVANCE_CARRY',
                'bill_no': '',
                'source_bill_no': adv.source_bill_no,
                'applied_to_bill_no': adv.applied_to_bill_no,
                'transaction_type': 'ADVANCE',
                'transaction': '',
                'amount': adv.amount,
                'payment_date': adv.payment_date,
                'received_by': adv.received_by,
                'notes': adv.notes,
                'status': 'Applied' if adv.applied_to_bill_no else 'Available',
                'water_bill': self._bill_detail(adv.applied_to_bill_no or adv.source_bill_no),
                'created_at': adv.created_at,
            })

        entries.sort(key=lambda x: (x['payment_date'], x['created_at']), reverse=True)
        serializer = CombinedLedgerSerializer(entries, many=True)
        return Response(serializer.data)


class BillingHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BillingHistorySerializer

    def get_queryset(self):
        qs = WaterBill.objects.all().order_by('due_date', 'created_at')
        customer_info_no = self.request.query_params.get('customer_info_no')
        if customer_info_no:
            qs = qs.filter(customer_info_no=customer_info_no)
        return qs


class ReadingLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReadingLogSerializer

    def get_queryset(self):
        qs = WaterBill.objects.all().order_by('customer_info_no')
        billing_period_code = self.request.query_params.get('billing_period_code')
        customer_info_no = self.request.query_params.get('customer_info_no')
        is_read = self.request.query_params.get('is_read')

        if billing_period_code:
            period = BillingPeriod.objects.filter(code=billing_period_code, is_closed=True).first()
            if not period:
                return WaterBill.objects.none()
            qs = qs.filter(billing_period_code=billing_period_code)
        if customer_info_no:
            qs = qs.filter(customer_info_no=customer_info_no).order_by('-created_at')
        if is_read == 'true':
            qs = qs.filter(reading_date__isnull=False)
        elif is_read == 'false':
            qs = qs.filter(reading_date__isnull=True)

        return qs
