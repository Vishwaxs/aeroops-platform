"""Flight endpoints. Reads require any authenticated user; writes require OPS/ADMIN."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session

from app.api.deps import get_current_user, require_roles
from app.db.session import get_session
from app.models import User
from app.models.enums import UserRole
from app.schemas.common import Message
from app.schemas.flight import FlightCreate, FlightRead, FlightUpdate
from app.services import flight_service

router = APIRouter(prefix="/flights", tags=["flights"])


@router.get("", response_model=list[FlightRead])
def list_flights(
    origin: str | None = Query(default=None, min_length=3, max_length=3),
    destination: str | None = Query(default=None, min_length=3, max_length=3),
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
    _user: User = Depends(get_current_user),
) -> list[FlightRead]:
    return flight_service.list_flights(
        session,
        origin=origin,
        destination=destination,
        status=status_filter,
        limit=limit,
        offset=offset,
    )


@router.get("/{flight_id}", response_model=FlightRead)
def get_flight(
    flight_id: int,
    session: Session = Depends(get_session),
    _user: User = Depends(get_current_user),
) -> FlightRead:
    return flight_service.get_flight(session, flight_id)


@router.post(
    "",
    response_model=FlightRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.OPS))],
)
def create_flight(data: FlightCreate, session: Session = Depends(get_session)) -> FlightRead:
    return flight_service.create_flight(session, data)


@router.patch(
    "/{flight_id}",
    response_model=FlightRead,
    dependencies=[Depends(require_roles(UserRole.OPS))],
)
def update_flight(
    flight_id: int, data: FlightUpdate, session: Session = Depends(get_session)
) -> FlightRead:
    return flight_service.update_flight(session, flight_id, data)


@router.delete(
    "/{flight_id}",
    response_model=Message,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def delete_flight(flight_id: int, session: Session = Depends(get_session)) -> Message:
    flight_service.delete_flight(session, flight_id)
    return Message(detail=f"Flight {flight_id} deleted")
