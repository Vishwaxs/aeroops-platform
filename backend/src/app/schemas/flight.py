"""Flight schemas with validation (IATA codes, seat counts, time ordering)."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.enums import FlightStatus


def _iata(value: str) -> str:
    code = value.strip().upper()
    if len(code) != 3 or not code.isalpha():
        raise ValueError("must be a 3-letter IATA airport code")
    return code


class FlightCreate(BaseModel):
    flight_number: str = Field(min_length=2, max_length=10)
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    aircraft: str = Field(min_length=2, max_length=20)
    total_seats: int = Field(ge=1, le=1000)

    _norm_origin = field_validator("origin")(_iata)
    _norm_destination = field_validator("destination")(_iata)

    @model_validator(mode="after")
    def _check_consistency(self) -> FlightCreate:
        if self.origin == self.destination:
            raise ValueError("origin and destination must differ")
        if self.arrival_time <= self.departure_time:
            raise ValueError("arrival_time must be after departure_time")
        return self


class FlightUpdate(BaseModel):
    departure_time: datetime | None = None
    arrival_time: datetime | None = None
    aircraft: str | None = Field(default=None, min_length=2, max_length=20)
    status: FlightStatus | None = None


class FlightRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    flight_number: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    aircraft: str
    total_seats: int
    available_seats: int
    status: FlightStatus
    created_at: datetime
