"""Crew member model."""

from __future__ import annotations

from sqlmodel import Field, SQLModel

from app.models.enums import CrewRole


class CrewMember(SQLModel, table=True):
    __tablename__ = "crew_members"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=120)
    role: str = Field(default=CrewRole.CABIN.value, max_length=20)
    license_no: str = Field(index=True, unique=True, max_length=30)
    base: str = Field(max_length=3, description="Home base IATA code")
    is_active: bool = Field(default=True)
