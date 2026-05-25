from django.contrib import admin
from .models import BillingPeriod, WaterBill, Payment


@admin.register(BillingPeriod)
class BillingPeriodAdmin(admin.ModelAdmin):
    list_display = ('code', 'date_start', 'date_end', 'due_date', 'is_closed')
    list_filter = ('is_closed',)


@admin.register(WaterBill)
class WaterBillAdmin(admin.ModelAdmin):
    list_display = ('bill_no', 'customer_info_no', 'billing_period_code', 'total_amount_due', 'amount_paid', 'balance', 'status')
    list_filter = ('status',)
    search_fields = ('bill_no', 'customer_info_no')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('invoice_no', 'bill_no', 'amount', 'payment_date', 'transaction_type', 'received_by')
    list_filter = ('transaction_type',)
    search_fields = ('invoice_no', 'bill_no')
