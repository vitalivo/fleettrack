# backend-fastapi/schemas.py
from pydantic import BaseModel
from datetime import datetime

class LocationUpdateCreate(BaseModel):
    vehicle_id: int
    latitude: float
    longitude: float

class LocationUpdateResponse(LocationUpdateCreate):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True