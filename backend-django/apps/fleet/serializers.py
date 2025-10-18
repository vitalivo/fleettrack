from rest_framework import serializers
from .models import Driver, Vehicle

class DriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = ['id', 'first_name', 'last_name', 'license_number', 'phone']

class VehicleSerializer(serializers.ModelSerializer):
    driver = DriverSerializer(read_only=True)  # ← Nested serializer

    class Meta:
        model = Vehicle
        fields = [
            'id', 'plate_number', 'brand', 'model', 'year',
            'vehicle_type', 'status', 'driver',
            'last_lat', 'last_lon', 'last_update'
        ]