from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CustomerViewSet, CustomerMeterViewSet

router = DefaultRouter()
router.register(r'customers', CustomerViewSet, basename='customer')
router.register(r'customer-meters', CustomerMeterViewSet, basename='customer-meter')

urlpatterns = [
    path('', include(router.urls)),
]
