"""Flight business logic."""

from __future__ import annotations

from sqlmodel import Session, select

from app.core.exceptions import ConflictError, NotFoundError
from app.models import Flight
from app.schemas.flight import FlightCreate, FlightUpdate


def list_flights(
    session: Session,
    *,
    origin: str | None = None,
    destination: str | None = None,
    status: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[Flight]:
    query = select(Flight)
    if origin:
        query = query.where(Flight.origin == origin.upper())
    if destination:
        query = query.where(Flight.destination == destination.upper())
    if status:
        query = query.where(Flight.status == status)
    query = query.order_by(Flight.departure_time).offset(offset).limit(limit)
    return list(session.exec(query).all())


def get_flight(session: Session, flight_id: int) -> Flight:
    flight = session.get(Flight, flight_id)
    if flight is None:
        raise NotFoundError(f"Flight {flight_id} not found")
    return flight


def create_flight(session: Session, data: FlightCreate) -> Flight:
    existing = session.exec(
        select(Flight).where(Flight.flight_number == data.flight_number)
    ).first()
    if existing is not None:
        raise ConflictError(f"Flight number {data.flight_number!r} already exists")

    flight = Flight(
        flight_number=data.flight_number,
        origin=data.origin,
        destination=data.destination,
        departure_time=data.departure_time,
        arrival_time=data.arrival_time,
        aircraft=data.aircraft,
        total_seats=data.total_seats,
        available_seats=data.total_seats,
    )
    session.add(flight)
    session.commit()
    session.refresh(flight)
    return flight


def update_flight(session: Session, flight_id: int, data: FlightUpdate) -> Flight:
    flight = get_flight(session, flight_id)
    payload = data.model_dump(exclude_unset=True)
    if "status" in payload and payload["status"] is not None:
        payload["status"] = payload["status"].value
    for field, value in payload.items():
        setattr(flight, field, value)

    if flight.arrival_time <= flight.departure_time:
        raise ConflictError("arrival_time must remain after departure_time")

    session.add(flight)
    session.commit()
    session.refresh(flight)
    return flight


def delete_flight(session: Session, flight_id: int) -> None:
    flight = get_flight(session, flight_id)
    session.delete(flight)
    session.commit()
