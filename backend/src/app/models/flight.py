"""Flight schedule model."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlmodel import Field, SQLModel

from app.models.enums import FlightStatus


class Flight(SQLModel, table=True):
    __tablename__ = "flights"

    id: int | None = Field(default=None, primary_key=True)
    flight_number: str = Field(index=True, max_length=10)
    origin: str = Field(max_length=3, description="Origin IATA code")
    destination: str = Field(max_length=3, description="Destination IATA code")
    departure_time: datetime
    arrival_time: datetime
    aircraft: str = Field(max_length=20)
    total_seats: int = Field(ge=1)
    available_seats: int = Field(ge=0)
    status: str = Field(default=FlightStatus.SCHEDULED.value, max_length=20)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
