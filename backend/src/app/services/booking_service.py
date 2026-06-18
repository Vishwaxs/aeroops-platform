"""Booking business logic — the core seat-inventory transaction.

Creating a booking atomically decrements the flight's available seats; cancelling
restores one. Sold-out and non-bookable flight states raise domain errors that the API
layer turns into 409/422 responses.
"""

from __future__ import annotations

from sqlmodel import Session, select

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models import Booking, Flight
from app.models.enums import BookingStatus, FlightStatus
from app.schemas.booking import BookingCreate

_NON_BOOKABLE = {FlightStatus.DEPARTED.value, FlightStatus.ARRIVED.value, FlightStatus.CANCELLED.value}


def list_bookings(session: Session, *, flight_id: int | None = None) -> list[Booking]:
    query = select(Booking)
    if flight_id is not None:
        query = query.where(Booking.flight_id == flight_id)
    return list(session.exec(query.order_by(Booking.created_at.desc())).all())


def get_booking(session: Session, booking_id: int) -> Booking:
    booking = session.get(Booking, booking_id)
    if booking is None:
        raise NotFoundError(f"Booking {booking_id} not found")
    return booking


def create_booking(session: Session, data: BookingCreate) -> Booking:
    flight = session.get(Flight, data.flight_id)
    if flight is None:
        raise NotFoundError(f"Flight {data.flight_id} not found")

    if flight.status in _NON_BOOKABLE:
        raise ValidationError(f"Flight {flight.flight_number} is not bookable ({flight.status})")

    if flight.available_seats <= 0:
        raise ConflictError(f"Flight {flight.flight_number} is sold out")

    flight.available_seats -= 1
    booking = Booking(
        flight_id=flight.id,
        passenger_name=data.passenger_name,
        seat_class=data.seat_class.value,
    )
    session.add(flight)
    session.add(booking)
    session.commit()
    session.refresh(booking)
    return booking


def cancel_booking(session: Session, booking_id: int) -> Booking:
    booking = get_booking(session, booking_id)
    if booking.status == BookingStatus.CANCELLED.value:
        return booking

    booking.status = BookingStatus.CANCELLED.value
    flight = session.get(Flight, booking.flight_id)
    if flight is not None and flight.available_seats < flight.total_seats:
        flight.available_seats += 1
        session.add(flight)
    session.add(booking)
    session.commit()
    session.refresh(booking)
    return booking
