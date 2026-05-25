from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BillingPeriodViewSet, WaterBillViewSet, PaymentViewSet, PaymentLogViewSet, AdvancePaymentViewSet, ItemLedgerViewSet, BillingHistoryViewSet, CombinedLedgerViewSet, ReadingLogViewSet

router = DefaultRouter()
router.register(r'billing-periods', BillingPeriodViewSet, basename='billing-period')
router.register(r'water-bills', WaterBillViewSet, basename='water-bill')
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'payment-logs', PaymentLogViewSet, basename='payment-log')
router.register(r'advance-payments', AdvancePaymentViewSet, basename='advance-payment')
router.register(r'item-ledger', ItemLedgerViewSet, basename='item-ledger')
router.register(r'billing-history', BillingHistoryViewSet, basename='billing-history')
router.register(r'reading-logs', ReadingLogViewSet, basename='reading-log')
router.register(r'combined-ledger', CombinedLedgerViewSet, basename='combined-ledger')

urlpatterns = [
    path('', include(router.urls)),
]
