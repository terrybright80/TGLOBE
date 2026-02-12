from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class LoadStatus(str, Enum):
    PENDING = "pending"
    MATCHED = "matched"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class LoadType(str, Enum):
    PERISHABLE = "perishable"
    FRAGILE = "fragile"
    HAZARDOUS = "hazardous"
    GENERAL = "general"
    HEAVY = "heavy"

class Load(BaseModel):
    id: str
    shipper_id: str
    pickup_location: dict
    dropoff_location: dict
    weight: float
    dimensions: Optional[dict] = None
    load_type: LoadType
    status: LoadStatus = LoadStatus.PENDING
    price: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.now)

class Transporter(BaseModel):
    id: str
    name: str
    current_location: dict
    vehicle_type: str
    vehicle_capacity: float
    rating: float = 0.0
    is_available: bool = True
    completed_trips: int = 0

class Match(BaseModel):
    load_id: str
    transporter_id: str
    distance: float
    estimated_price: float
    estimated_time: int  # minutes
    score: float  # 0-100 matching score
    created_at: datetime = Field(default_factory=datetime.now)