import uuid

from pydantic import BaseModel,Field
from typing import List
from datetime import datetime

class EventCreateRequest(BaseModel):
    name: str
    total_seats: int = Field(gt=0,description="Total number of seats must be postive")

class HoldCreateRequest(BaseModel):
    event_id : uuid.UUID
    qty : int = Field(gt=0,description="Quantity must be positive")

class BookRequest(BaseModel):
    hold_id : uuid.UUID
    payment_token : str

class EventResponse(BaseModel):
    event_id : uuid.UUID
    total_seats : int
    created_at : datetime

class HoldResponse(BaseModel):
    hold_id : uuid.UUID
    expires_at : datetime
    payment_token : str

class BookingResponse(BaseModel):
    booking_id : uuid.UUID

class EventStatusResponse(BaseModel):
    total: int
    available: int
    held: int
    booked: int