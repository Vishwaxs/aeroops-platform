"""Authentication & user business logic."""

from __future__ import annotations

from sqlmodel import Session, select

from app.core.exceptions import ConflictError
from app.core.security import hash_password, verify_password
from app.models import User
from app.schemas.auth import RegisterRequest


def get_user_by_email(session: Session, email: str) -> User | None:
    return session.exec(select(User).where(User.email == email)).first()


def create_user(session: Session, data: RegisterRequest) -> User:
    if get_user_by_email(session, data.email) is not None:
        raise ConflictError(f"A user with email {data.email!r} already exists")

    user = User(
        email=str(data.email),
        full_name=data.full_name,
        hashed_password=hash_password(data.password),
        role=data.role.value,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def authenticate(session: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(session, email)
    if user is None or not user.is_active:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
