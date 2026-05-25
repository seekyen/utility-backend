from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import Customer, CustomerMeter
from .serializers import CustomerSerializer, CustomerReadSerializer, CustomerUpdateSerializer, CustomerMeterSerializer, CustomerBillingSerializer
from .utils import generate_customer_info_no


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all().order_by('id')

    def get_serializer_class(self):
        if self.action in ('list', 'retrieve'):
            return CustomerReadSerializer
        if self.action in ('update', 'partial_update'):
            return CustomerUpdateSerializer
        return CustomerSerializer

    def perform_create(self, serializer):
        serializer.save(customer_info_no=generate_customer_info_no(Customer))

    @action(detail=False, methods=['get'], url_path='search')
    def search(self, request):
        query = request.query_params.get('q', '').strip()
        if not query:
            return Response([])
        customers = Customer.objects.filter(
            Q(customer_info_no__icontains=query) |
            Q(first_name__icontains=query) |
            Q(surname__icontains=query)
        ).order_by('surname', 'first_name')
        serializer = CustomerBillingSerializer(customers, many=True)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        customer = self.get_object()
        customer.status = 'Disconnected'
        customer.save()
        return Response({'detail': 'Customer disconnected.'}, status=status.HTTP_200_OK)


class CustomerMeterViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerMeterSerializer

    def get_queryset(self):
        qs = CustomerMeter.objects.all().order_by('id')
        customer_info_no = self.request.query_params.get('customer_info_no')
        if customer_info_no:
            qs = qs.filter(customer_info_no=customer_info_no)
        return qs

    def perform_create(self, serializer):
        meter = serializer.save()
        Customer.objects.filter(customer_info_no=meter.customer_info_no).update(status=Customer.ACTIVE)

    def destroy(self, request, *args, **kwargs):
        meter = self.get_object()
        meter.status = False
        meter.save()
        return Response({'detail': 'Meter deactivated.'}, status=status.HTTP_200_OK)
