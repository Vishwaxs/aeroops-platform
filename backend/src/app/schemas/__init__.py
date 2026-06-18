"""Pydantic request/response schemas (the API contract)."""

from app.schemas.auth import RegisterRequest, Token, UserRead
from app.schemas.booking import BookingCreate, BookingRead
from app.schemas.common import HealthResponse, Message
from app.schemas.crew import CrewCreate, CrewRead, CrewUpdate
from app.schemas.flight import FlightCreate, FlightRead, FlightUpdate

__all__ = [
    "BookingCreate",
    "BookingRead",
    "CrewCreate",
    "CrewRead",
    "CrewUpdate",
    "FlightCreate",
    "FlightRead",
    "FlightUpdate",
    "HealthResponse",
    "Message",
    "RegisterRequest",
    "Token",
    "UserRead",
]
