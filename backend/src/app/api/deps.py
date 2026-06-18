"""Shared API dependencies: current-user resolution and role-based access control."""

from __future__ import annotations

from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from app.core.config import Settings, get_settings
from app.core.security import decode_access_token
from app.db.session import get_session
from app.models import User
from app.models.enums import UserRole
from app.services.auth_service import get_user_by_email

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{get_settings().api_v1_prefix.lstrip('/')}/auth/login"
)

_CREDENTIALS_EXC = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> User:
    try:
        payload = decode_access_token(token, settings)
    except jwt.PyJWTError:
        raise _CREDENTIALS_EXC from None

    email = payload.get("sub")
    if not email:
        raise _CREDENTIALS_EXC

    user = get_user_by_email(session, email)
    if user is None or not user.is_active:
        raise _CREDENTIALS_EXC
    return user


def require_roles(*roles: UserRole) -> Callable[..., User]:
    """Build a dependency that allows only the given roles (and always ADMIN)."""
    allowed = {role.value for role in roles} | {UserRole.ADMIN.value}

    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions for this operation",
            )
        return user

    return _checker
