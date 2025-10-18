# apps/fleet/views.py
from rest_framework import generics
from .models import Vehicle
from .serializers import VehicleSerializer
from django.db import connection
import logging

logger = logging.getLogger(__name__)

class VehicleListAPIView(generics.ListAPIView):
    queryset = Vehicle.objects.select_related('driver')
    serializer_class = VehicleSerializer

    def list(self, request, *args, **kwargs):
        # Логируем SQL для анализа N+1
        logger.info(f"Before query: {len(connection.queries)} queries")
        
        response = super().list(request, *args, **kwargs)
        
        logger.info(f"After query: {len(connection.queries)} queries")
        for i, q in enumerate(connection.queries[-5:]):
            logger.debug(f"Query {i}: {q['sql'][:200]}")
        
        return response
