"""Shared, cross-cutting schemas."""

from __future__ import annotations

from pydantic import BaseModel


class Message(BaseModel):
    detail: str


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str
    database: str
    cache: str
