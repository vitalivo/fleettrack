from django.db import models
from django.contrib.auth import get_user_model
from .services.kafka_service import send_vehicle_update

User = get_user_model()

class Driver(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    first_name = models.CharField(max_length=100, verbose_name="Имя")
    last_name = models.CharField(max_length=100, verbose_name="Фамилия")
    license_number = models.CharField(max_length=50, unique=True, verbose_name="Номер водительского удостоверения")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    class Meta:
        db_table = 'fleet_driver'
        verbose_name = "Водитель"
        verbose_name_plural = "Водители"
        ordering = ['last_name']
        
class Vehicle(models.Model):
    VEHICLE_TYPES = (
        ('car', 'Легковой автомобиль'),
        ('truck', 'Грузовик'),
        ('bus', 'Автобус'),
        ('forklift', 'Погрузчик'),
    )

    STATUS_CHOICES = (
        ('active', 'Активен'),
        ('maintenance', 'В ремонте'),
        ('inactive', 'Не используется'),
    )

    plate_number = models.CharField(max_length=20, unique=True, verbose_name="Госномер")
    model = models.CharField(max_length=100, verbose_name="Модель")
    brand = models.CharField(max_length=100, verbose_name="Марка")
    year = models.PositiveIntegerField(verbose_name="Год выпуска")
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPES, verbose_name="Тип ТС")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="Статус")
    
    # Связь с водителем
    driver = models.ForeignKey(
        Driver,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='vehicles',
        verbose_name="Водитель"
    )
    
    # Последние координаты (денормализация для быстрого доступа)
    last_lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Последняя широта")
    last_lon = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Последняя долгота")
    last_update = models.DateTimeField(null=True, blank=True, verbose_name="Время последнего обновления")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        
        send_vehicle_update({
            'id': self.id,
            'plate_number': self.plate_number,
            'brand': self.brand,
            'model': self.model,
            'year': self.year,
            'vehicle_type': self.vehicle_type,
            'status': self.status,
            'driver_id': self.driver.id if self.driver else None,
            'last_lat': str(self.last_lat) if self.last_lat else None,
            'last_lon': str(self.last_lon) if self.last_lon else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        })

    def __str__(self):
        return f"{self.brand} {self.model} ({self.plate_number})"

    class Meta:
        db_table = 'fleet_vehicle'
        verbose_name = "Транспортное средство"
        verbose_name_plural = "Транспортные средства"
        ordering = ['brand', 'model']
        indexes = [
            models.Index(fields=['status'], name='idx_vehicle_status'),
            models.Index(fields=['plate_number'], name='idx_vehicle_plate'),
            models.Index(fields=['driver'], name='idx_vehicle_driver'),
        ]        