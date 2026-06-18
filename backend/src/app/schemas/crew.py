"""Crew schemas."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import CrewRole


def _iata(value: str) -> str:
    code = value.strip().upper()
    if len(code) != 3 or not code.isalpha():
        raise ValueError("must be a 3-letter IATA airport code")
    return code


class CrewCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    role: CrewRole = CrewRole.CABIN
    license_no: str = Field(min_length=3, max_length=30)
    base: str

    _norm_base = field_validator("base")(_iata)


class CrewUpdate(BaseModel):
    role: CrewRole | None = None
    base: str | None = None
    is_active: bool | None = None

    @field_validator("base")
    @classmethod
    def _norm_base(cls, value: str | None) -> str | None:
        return _iata(value) if value is not None else None


class CrewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    role: CrewRole
    license_no: str
    base: str
    is_active: bool
