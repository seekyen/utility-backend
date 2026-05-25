from django.contrib import admin
from .models import MainSupply, Project, Classification, ChargeType, DiscountType, TransactionType


@admin.register(MainSupply)
class MainSupplyAdmin(admin.ModelAdmin):
    list_display = ('code', 'description', 'status')
    list_filter = ('status',)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'main_supply', 'description', 'status')
    list_filter = ('status',)


@admin.register(Classification)
class ClassificationAdmin(admin.ModelAdmin):
    list_display = ('code', 'description', 'status')
    list_filter = ('status',)


@admin.register(ChargeType)
class ChargeTypeAdmin(admin.ModelAdmin):
    list_display = ('code', 'description', 'status')
    list_filter = ('status',)


@admin.register(DiscountType)
class DiscountTypeAdmin(admin.ModelAdmin):
    list_display = ('code', 'description', 'discount_percent', 'capping_sqm', 'status')
    list_filter = ('status',)


@admin.register(TransactionType)
class TransactionTypeAdmin(admin.ModelAdmin):
    list_display = ('code', 'description', 'status')
    list_filter = ('status',)
