"""Booking schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import BookingStatus, SeatClass


class BookingCreate(BaseModel):
    flight_id: int = Field(ge=1)
    passenger_name: str = Field(min_length=1, max_length=120)
    seat_class: SeatClass = SeatClass.ECONOMY


class BookingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    flight_id: int
    passenger_name: str
    seat_class: SeatClass
    status: BookingStatus
    created_at: datetime
