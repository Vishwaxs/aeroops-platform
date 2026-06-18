"""Booking endpoints. Reads require authentication; create/cancel require OPS/ADMIN."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session

from app.api.deps import get_current_user, require_roles
from app.db.session import get_session
from app.models import User
from app.models.enums import UserRole
from app.schemas.booking import BookingCreate, BookingRead
from app.services import booking_service

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.get("", response_model=list[BookingRead])
def list_bookings(
    flight_id: int | None = Query(default=None, ge=1),
    session: Session = Depends(get_session),
    _user: User = Depends(get_current_user),
) -> list[BookingRead]:
    return booking_service.list_bookings(session, flight_id=flight_id)


@router.get("/{booking_id}", response_model=BookingRead)
def get_booking(
    booking_id: int,
    session: Session = Depends(get_session),
    _user: User = Depends(get_current_user),
) -> BookingRead:
    return booking_service.get_booking(session, booking_id)


@router.post(
    "",
    response_model=BookingRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.OPS))],
)
def create_booking(data: BookingCreate, session: Session = Depends(get_session)) -> BookingRead:
    return booking_service.create_booking(session, data)


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingRead,
    dependencies=[Depends(require_roles(UserRole.OPS))],
)
def cancel_booking(booking_id: int, session: Session = Depends(get_session)) -> BookingRead:
    return booking_service.cancel_booking(session, booking_id)
