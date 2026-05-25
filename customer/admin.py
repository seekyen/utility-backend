from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('customer_info_no', 'surname', 'first_name', 'main_supply', 'project', 'classification', 'status')
    list_filter = ('status', 'main_supply', 'project', 'classification')
    search_fields = ('customer_info_no', 'first_name', 'surname', 'email')
