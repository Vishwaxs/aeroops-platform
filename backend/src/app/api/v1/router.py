"""Aggregate all v1 routers under a single APIRouter."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import auth, bookings, crew, flights

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(flights.router)
api_router.include_router(crew.router)
api_router.include_router(bookings.router)
