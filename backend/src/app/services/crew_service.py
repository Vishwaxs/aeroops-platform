"""Crew business logic."""

from __future__ import annotations

from sqlmodel import Session, select

from app.core.exceptions import ConflictError, NotFoundError
from app.models import CrewMember
from app.schemas.crew import CrewCreate, CrewUpdate


def list_crew(session: Session, *, base: str | None = None, active_only: bool = False) -> list[CrewMember]:
    query = select(CrewMember)
    if base:
        query = query.where(CrewMember.base == base.upper())
    if active_only:
        query = query.where(CrewMember.is_active == True)  # noqa: E712 (SQL boolean comparison)
    return list(session.exec(query.order_by(CrewMember.name)).all())


def get_crew(session: Session, crew_id: int) -> CrewMember:
    crew = session.get(CrewMember, crew_id)
    if crew is None:
        raise NotFoundError(f"Crew member {crew_id} not found")
    return crew


def create_crew(session: Session, data: CrewCreate) -> CrewMember:
    existing = session.exec(
        select(CrewMember).where(CrewMember.license_no == data.license_no)
    ).first()
    if existing is not None:
        raise ConflictError(f"License {data.license_no!r} already registered")

    crew = CrewMember(
        name=data.name,
        role=data.role.value,
        license_no=data.license_no,
        base=data.base,
    )
    session.add(crew)
    session.commit()
    session.refresh(crew)
    return crew


def update_crew(session: Session, crew_id: int, data: CrewUpdate) -> CrewMember:
    crew = get_crew(session, crew_id)
    payload = data.model_dump(exclude_unset=True)
    if "role" in payload and payload["role"] is not None:
        payload["role"] = payload["role"].value
    for field, value in payload.items():
        setattr(crew, field, value)
    session.add(crew)
    session.commit()
    session.refresh(crew)
    return crew
