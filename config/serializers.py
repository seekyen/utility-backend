from rest_framework import serializers
from .models import (
    MainSupply, Project, Classification, ChargeType, DiscountType, TransactionType,
    WaterTariff, WaterTariffStep, ChargeTariff, ChargeTariffStep,
)


class MainSupplySerializer(serializers.ModelSerializer):
    project_count = serializers.SerializerMethodField()

    def get_project_count(self, obj):
        return Project.objects.filter(main_supply=obj.code).count()

    class Meta:
        model = MainSupply
        fields = ['id', 'code', 'description', 'status', 'project_count']
        read_only_fields = ['id', 'code']


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'code', 'main_supply', 'description', 'status']
        read_only_fields = ['id', 'code']


class ClassificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classification
        fields = ['id', 'code', 'description', 'status']
        read_only_fields = ['id', 'code']


class ChargeTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChargeType
        fields = ['id', 'code', 'description', 'status']
        read_only_fields = ['id', 'code']


class DiscountTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscountType
        fields = ['id', 'code', 'description', 'discount_percent', 'capping_sqm', 'status']
        read_only_fields = ['id', 'code']


class TransactionTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionType
        fields = ['id', 'code', 'description', 'status']
        read_only_fields = ['id', 'code']


class WaterTariffStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = WaterTariffStep
        fields = ['id', 'min_cbm', 'max_cbm', 'rate', 'is_flat_rate']


class WaterTariffSerializer(serializers.ModelSerializer):
    steps = WaterTariffStepSerializer(many=True, write_only=True)

    class Meta:
        model = WaterTariff
        fields = ['id', 'code', 'main_supply', 'project', 'classification', 'vat_rate', 'penalty', 'status', 'steps']
        read_only_fields = ['id', 'code']

    def validate(self, attrs):
        instance = self.instance
        main_supply = attrs.get('main_supply', getattr(instance, 'main_supply', None))
        project = attrs.get('project', getattr(instance, 'project', None))
        qs = WaterTariff.objects.filter(main_supply=main_supply, project=project)
        if instance:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                {'detail': f'Water tariff for Main Supply "{main_supply}" and Project "{project}" already exists.'}
            )
        return attrs

    def create(self, validated_data):
        steps_data = validated_data.pop('steps', [])
        tariff = WaterTariff.objects.create(**validated_data)
        for step in steps_data:
            WaterTariffStep.objects.create(tariff_code=tariff.code, **step)
        return tariff

    def update(self, instance, validated_data):
        steps_data = validated_data.pop('steps', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if steps_data is not None:
            WaterTariffStep.objects.filter(tariff_code=instance.code).delete()
            for step in steps_data:
                WaterTariffStep.objects.create(tariff_code=instance.code, **step)
        return instance

    def to_representation(self, instance):
        data = super().to_representation(instance)
        steps = WaterTariffStep.objects.filter(tariff_code=instance.code)
        data['steps'] = WaterTariffStepSerializer(steps, many=True).data
        return data


class ChargeTariffStepSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChargeTariffStep
        fields = ['id', 'min_cbm', 'max_cbm', 'rate', 'is_flat_rate']


class ChargeTariffSerializer(serializers.ModelSerializer):
    steps = ChargeTariffStepSerializer(many=True, write_only=True)

    class Meta:
        model = ChargeTariff
        fields = ['id', 'code', 'main_supply', 'project', 'classification', 'charge_type', 'vat_rate', 'penalty', 'status', 'steps']
        read_only_fields = ['id', 'code']

    def validate(self, attrs):
        instance = self.instance
        main_supply = attrs.get('main_supply', getattr(instance, 'main_supply', None))
        project = attrs.get('project', getattr(instance, 'project', None))
        charge_type = attrs.get('charge_type', getattr(instance, 'charge_type', None))
        qs = ChargeTariff.objects.filter(main_supply=main_supply, project=project, charge_type=charge_type)
        if instance:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                {'detail': f'Charge tariff for Main Supply "{main_supply}", Project "{project}" and Charge Type "{charge_type}" already exists.'}
            )
        return attrs

    def create(self, validated_data):
        steps_data = validated_data.pop('steps', [])
        tariff = ChargeTariff.objects.create(**validated_data)
        for step in steps_data:
            ChargeTariffStep.objects.create(tariff_code=tariff.code, **step)
        return tariff

    def update(self, instance, validated_data):
        steps_data = validated_data.pop('steps', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if steps_data is not None:
            ChargeTariffStep.objects.filter(tariff_code=instance.code).delete()
            for step in steps_data:
                ChargeTariffStep.objects.create(tariff_code=instance.code, **step)
        return instance

    def to_representation(self, instance):
        data = super().to_representation(instance)
        steps = ChargeTariffStep.objects.filter(tariff_code=instance.code)
        data['steps'] = ChargeTariffStepSerializer(steps, many=True).data
        return data


class WaterTariffReadSerializer(serializers.ModelSerializer):
    steps = serializers.SerializerMethodField()
    main_supply_description = serializers.SerializerMethodField()
    project_description = serializers.SerializerMethodField()
    classification_description = serializers.SerializerMethodField()

    def get_steps(self, obj):
        steps = WaterTariffStep.objects.filter(tariff_code=obj.code)
        return WaterTariffStepSerializer(steps, many=True).data

    def get_main_supply_description(self, obj):
        ms = MainSupply.objects.filter(code=obj.main_supply).first()
        return ms.description if ms else None

    def get_project_description(self, obj):
        proj = Project.objects.filter(code=obj.project).first()
        return proj.description if proj else None

    def get_classification_description(self, obj):
        cls = Classification.objects.filter(code=obj.classification).first()
        return cls.description if cls else None

    class Meta:
        model = WaterTariff
        fields = [
            'id', 'code',
            'main_supply', 'main_supply_description',
            'project', 'project_description',
            'classification', 'classification_description',
            'vat_rate', 'penalty', 'status', 'steps',
        ]


class ChargeTariffReadSerializer(serializers.ModelSerializer):
    steps = serializers.SerializerMethodField()
    main_supply_description = serializers.SerializerMethodField()
    project_description = serializers.SerializerMethodField()
    classification_description = serializers.SerializerMethodField()
    charge_type_description = serializers.SerializerMethodField()

    def get_steps(self, obj):
        steps = ChargeTariffStep.objects.filter(tariff_code=obj.code)
        return ChargeTariffStepSerializer(steps, many=True).data

    def get_main_supply_description(self, obj):
        ms = MainSupply.objects.filter(code=obj.main_supply).first()
        return ms.description if ms else None

    def get_project_description(self, obj):
        proj = Project.objects.filter(code=obj.project).first()
        return proj.description if proj else None

    def get_classification_description(self, obj):
        cls = Classification.objects.filter(code=obj.classification).first()
        return cls.description if cls else None

    def get_charge_type_description(self, obj):
        ct = ChargeType.objects.filter(code=obj.charge_type).first()
        return ct.description if ct else None

    class Meta:
        model = ChargeTariff
        fields = [
            'id', 'code',
            'main_supply', 'main_supply_description',
            'project', 'project_description',
            'classification', 'classification_description',
            'charge_type', 'charge_type_description',
            'vat_rate', 'penalty', 'status', 'steps',
        ]
