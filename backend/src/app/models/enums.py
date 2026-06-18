"""Domain enumerations.

Stored as plain strings in the database (portable across SQLite and PostgreSQL) and
validated against these enums at the schema boundary.
"""

from __future__ import annotations

from enum import Enum


class UserRole(str, Enum):
    ADMIN = "admin"
    OPS = "ops"
    VIEWER = "viewer"


class FlightStatus(str, Enum):
    SCHEDULED = "scheduled"
    BOARDING = "boarding"
    DEPARTED = "departed"
    ARRIVED = "arrived"
    DELAYED = "delayed"
    CANCELLED = "cancelled"


class CrewRole(str, Enum):
    CAPTAIN = "captain"
    FIRST_OFFICER = "first_officer"
    CABIN = "cabin"


class SeatClass(str, Enum):
    ECONOMY = "economy"
    BUSINESS = "business"


class BookingStatus(str, Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
