"""Idempotent demo seeding so a fresh deployment has something to show.

Creates one user per role and a handful of flights/crew. Re-running is a no-op once the
admin user exists. The default passwords are clearly non-production demo values.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlmodel import Session, select

from app.core.security import hash_password
from app.models import CrewMember, Flight, User
from app.models.enums import CrewRole, FlightStatus, UserRole

DEMO_USERS = [
    ("admin@aeroops.dev", "Ada Admin", UserRole.ADMIN, "admin12345"),
    ("ops@aeroops.dev", "Otto Ops", UserRole.OPS, "ops12345"),
    ("viewer@aeroops.dev", "Vera Viewer", UserRole.VIEWER, "viewer12345"),
]


def _sample_flights() -> list[Flight]:
    base = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    rows = [
        ("QP1101", "BLR", "DEL", 2, 180, "A320neo"),
        ("QP1202", "DEL", "BOM", 5, 180, "A320neo"),
        ("QP1303", "BOM", "GOI", 8, 186, "A320"),
        ("QP1404", "HYD", "BLR", 1, 180, "A320neo"),
    ]
    flights: list[Flight] = []
    for number, origin, dest, dep_offset, dur_min, aircraft in rows:
        dep = base + timedelta(hours=dep_offset)
        flights.append(
            Flight(
                flight_number=number,
                origin=origin,
                destination=dest,
                departure_time=dep,
                arrival_time=dep + timedelta(minutes=dur_min),
                aircraft=aircraft,
                total_seats=180,
                available_seats=180,
                status=FlightStatus.SCHEDULED.value,
            )
        )
    return flights


def _sample_crew() -> list[CrewMember]:
    return [
        CrewMember(name="Capt. R. Mehta", role=CrewRole.CAPTAIN.value, license_no="ATPL-1001", base="BLR"),
        CrewMember(name="F/O S. Iyer", role=CrewRole.FIRST_OFFICER.value, license_no="CPL-2002", base="DEL"),
        CrewMember(name="P. Nair", role=CrewRole.CABIN.value, license_no="CC-3003", base="BOM"),
    ]


def seed_demo(session: Session) -> None:
    if session.exec(select(User)).first() is not None:
        return  # already seeded

    for email, name, role, password in DEMO_USERS:
        session.add(
            User(
                email=email,
                full_name=name,
                hashed_password=hash_password(password),
                role=role.value,
            )
        )
    for flight in _sample_flights():
        session.add(flight)
    for crew in _sample_crew():
        session.add(crew)
    session.commit()
