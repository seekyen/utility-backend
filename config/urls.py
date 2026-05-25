from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MainSupplyViewSet, ProjectViewSet, ClassificationViewSet,
    ChargeTypeViewSet, DiscountTypeViewSet, TransactionTypeViewSet,
    WaterTariffViewSet, ChargeTariffViewSet,
)

router = DefaultRouter()
router.register(r'main-supplies', MainSupplyViewSet, basename='main-supply')
router.register(r'projects', ProjectViewSet, basename='project')
router.register(r'classifications', ClassificationViewSet, basename='classification')
router.register(r'charge-types', ChargeTypeViewSet, basename='charge-type')
router.register(r'discount-types', DiscountTypeViewSet, basename='discount-type')
router.register(r'transaction-types', TransactionTypeViewSet, basename='transaction-type')
router.register(r'water-tariffs', WaterTariffViewSet, basename='water-tariff')
router.register(r'charge-tariffs', ChargeTariffViewSet, basename='charge-tariff')

urlpatterns = [
    path('', include(router.urls)),
]
