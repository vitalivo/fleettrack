# backend-fastapi/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class LocationUpdate(Base):
    __tablename__ = 'fleet_locationupdate'

    id = Column(Integer, primary_key=True)
    vehicle_id = Column(Integer, ForeignKey('fleet_vehicle.id'), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)