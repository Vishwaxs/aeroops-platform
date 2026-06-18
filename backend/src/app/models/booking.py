"""Passenger booking model."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlmodel import Field, SQLModel

from app.models.enums import BookingStatus, SeatClass


class Booking(SQLModel, table=True):
    __tablename__ = "bookings"

    id: int | None = Field(default=None, primary_key=True)
    flight_id: int = Field(foreign_key="flights.id", index=True)
    passenger_name: str = Field(max_length=120)
    seat_class: str = Field(default=SeatClass.ECONOMY.value, max_length=20)
    status: str = Field(default=BookingStatus.CONFIRMED.value, max_length=20)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
