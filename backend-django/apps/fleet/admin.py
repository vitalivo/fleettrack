# apps/fleet/admin.py
from django.contrib import admin
from .models import Driver, Vehicle

@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'license_number', 'phone')
    search_fields = ('first_name', 'last_name', 'license_number')
    list_filter = ('created_at',)
    ordering = ('last_name',)

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'brand', 'model', 'year', 'status', 'driver')
    list_editable = ('status',)
    search_fields = ('plate_number', 'brand', 'model')
    list_filter = ('status', 'vehicle_type', 'year')
    autocomplete_fields = ('driver',)
    ordering = ('brand', 'model')