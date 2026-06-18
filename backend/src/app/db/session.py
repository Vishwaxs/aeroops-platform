"""Engine + session lifecycle.

A single module-level engine is created from ``DATABASE_URL``. SQLite needs
``check_same_thread=False`` to be usable across FastAPI's threadpool; PostgreSQL needs
a pre-ping to survive idle-connection drops. ``get_session`` is the FastAPI dependency.
"""

from __future__ import annotations

from collections.abc import Iterator

from sqlmodel import Session, SQLModel, create_engine

from app.core.config import get_settings

_settings = get_settings()

_connect_args = {"check_same_thread": False} if _settings.is_sqlite else {}
engine = create_engine(
    _settings.database_url,
    echo=False,
    pool_pre_ping=not _settings.is_sqlite,
    connect_args=_connect_args,
)


def init_db() -> None:
    """Create all tables. Importing ``app.models`` registers them on the metadata."""
    import app.models  # noqa: F401  (side-effect: populate SQLModel.metadata)

    SQLModel.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
