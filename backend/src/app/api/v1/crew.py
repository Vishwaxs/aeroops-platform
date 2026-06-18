"""Crew endpoints. Reads require authentication; writes require OPS/ADMIN."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session

from app.api.deps import get_current_user, require_roles
from app.db.session import get_session
from app.models import User
from app.models.enums import UserRole
from app.schemas.crew import CrewCreate, CrewRead, CrewUpdate
from app.services import crew_service

router = APIRouter(prefix="/crew", tags=["crew"])


@router.get("", response_model=list[CrewRead])
def list_crew(
    base: str | None = Query(default=None, min_length=3, max_length=3),
    active_only: bool = Query(default=False),
    session: Session = Depends(get_session),
    _user: User = Depends(get_current_user),
) -> list[CrewRead]:
    return crew_service.list_crew(session, base=base, active_only=active_only)


@router.get("/{crew_id}", response_model=CrewRead)
def get_crew(
    crew_id: int,
    session: Session = Depends(get_session),
    _user: User = Depends(get_current_user),
) -> CrewRead:
    return crew_service.get_crew(session, crew_id)


@router.post(
    "",
    response_model=CrewRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.OPS))],
)
def create_crew(data: CrewCreate, session: Session = Depends(get_session)) -> CrewRead:
    return crew_service.create_crew(session, data)


@router.patch(
    "/{crew_id}",
    response_model=CrewRead,
    dependencies=[Depends(require_roles(UserRole.OPS))],
)
def update_crew(
    crew_id: int, data: CrewUpdate, session: Session = Depends(get_session)
) -> CrewRead:
    return crew_service.update_crew(session, crew_id, data)
