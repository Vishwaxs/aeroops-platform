"""Test harness: an isolated in-memory database and ready-made RBAC clients.

Each test gets a fresh schema (created/dropped per test) on a shared in-memory SQLite
engine, with ``get_session`` overridden so the app and the test see the same data.
Lifespan side effects (file DB, seeding) are disabled via env before the app imports.
"""

from __future__ import annotations

import os

os.environ.setdefault("AUTO_CREATE_TABLES", "false")
os.environ.setdefault("SEED_ON_STARTUP", "false")
os.environ.setdefault("JWT_SECRET", "test-secret")

from collections.abc import Iterator  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402
from sqlmodel import Session, SQLModel, create_engine  # noqa: E402

import app.models  # noqa: E402,F401  (register tables on the metadata)
from app.db.seed import seed_demo  # noqa: E402
from app.db.session import get_session  # noqa: E402
from app.main import app  # noqa: E402

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@pytest.fixture
def session() -> Iterator[Session]:
    SQLModel.metadata.create_all(test_engine)
    with Session(test_engine) as db_session:
        yield db_session
    SQLModel.metadata.drop_all(test_engine)


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    def _override_get_session() -> Iterator[Session]:
        with Session(test_engine) as request_session:
            yield request_session

    app.dependency_overrides[get_session] = _override_get_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def seed_users(session: Session) -> None:
    seed_demo(session)


def _login(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login", data={"username": email, "password": password}
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def admin_headers(client: TestClient, seed_users: None) -> dict[str, str]:
    return _login(client, "admin@aeroops.dev", "admin12345")


@pytest.fixture
def ops_headers(client: TestClient, seed_users: None) -> dict[str, str]:
    return _login(client, "ops@aeroops.dev", "ops12345")


@pytest.fixture
def viewer_headers(client: TestClient, seed_users: None) -> dict[str, str]:
    return _login(client, "viewer@aeroops.dev", "viewer12345")
