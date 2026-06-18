"""Domain exceptions.

Services raise these instead of HTTP errors, keeping business logic decoupled from the
web framework. ``main.py`` registers a single handler that maps them to JSON responses,
so the API layer stays thin and consistent.
"""

from __future__ import annotations


class DomainError(Exception):
    """Base class for expected, client-facing domain errors."""

    status_code: int = 400

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class NotFoundError(DomainError):
    status_code = 404


class ConflictError(DomainError):
    status_code = 409


class ValidationError(DomainError):
    status_code = 422
