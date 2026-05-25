from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import (
    MainSupply, Project, Classification, ChargeType, DiscountType, TransactionType,
    WaterTariff, ChargeTariff,
)
from .serializers import (
    MainSupplySerializer, ProjectSerializer, ClassificationSerializer,
    ChargeTypeSerializer, DiscountTypeSerializer, TransactionTypeSerializer,
    WaterTariffSerializer, WaterTariffReadSerializer,
    ChargeTariffSerializer, ChargeTariffReadSerializer,
)
from .utils import generate_code


class SoftDeleteViewSet(viewsets.ModelViewSet):
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.status = False
        instance.save()
        return Response({'detail': 'Record disabled.'}, status=status.HTTP_200_OK)


class MainSupplyViewSet(SoftDeleteViewSet):
    queryset = MainSupply.objects.all().order_by('id')
    serializer_class = MainSupplySerializer

    def perform_create(self, serializer):
        serializer.save(code=generate_code(MainSupply, 'MS'))


class ProjectViewSet(SoftDeleteViewSet):
    queryset = Project.objects.all().order_by('id')
    serializer_class = ProjectSerializer

    def perform_create(self, serializer):
        serializer.save(code=generate_code(Project, 'PRJ'))


class ClassificationViewSet(SoftDeleteViewSet):
    queryset = Classification.objects.all().order_by('id')
    serializer_class = ClassificationSerializer

    def perform_create(self, serializer):
        serializer.save(code=generate_code(Classification, 'CLS'))


class ChargeTypeViewSet(SoftDeleteViewSet):
    queryset = ChargeType.objects.all().order_by('id')
    serializer_class = ChargeTypeSerializer

    def perform_create(self, serializer):
        serializer.save(code=generate_code(ChargeType, 'CHT'))


class DiscountTypeViewSet(SoftDeleteViewSet):
    queryset = DiscountType.objects.all().order_by('id')
    serializer_class = DiscountTypeSerializer

    def perform_create(self, serializer):
        serializer.save(code=generate_code(DiscountType, 'DSC'))


class TransactionTypeViewSet(SoftDeleteViewSet):
    queryset = TransactionType.objects.all().order_by('id')
    serializer_class = TransactionTypeSerializer

    def perform_create(self, serializer):
        serializer.save(code=generate_code(TransactionType, 'TRT'))


class WaterTariffViewSet(SoftDeleteViewSet):
    queryset = WaterTariff.objects.all().order_by('id')

    def get_serializer_class(self):
        if self.action in ('list', 'retrieve'):
            return WaterTariffReadSerializer
        return WaterTariffSerializer

    def perform_create(self, serializer):
        serializer.save(code=generate_code(WaterTariff, 'WT'))


class ChargeTariffViewSet(SoftDeleteViewSet):
    queryset = ChargeTariff.objects.all().order_by('id')

    def get_serializer_class(self):
        if self.action in ('list', 'retrieve'):
            return ChargeTariffReadSerializer
        return ChargeTariffSerializer

    def perform_create(self, serializer):
        serializer.save(code=generate_code(ChargeTariff, 'CTF'))
