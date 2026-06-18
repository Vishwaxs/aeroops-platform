"""Auth endpoints: register, admin user-creation, login (OAuth2), and profile."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from app.api.deps import get_current_user, require_roles
from app.core.config import Settings, get_settings
from app.core.security import create_access_token
from app.db.session import get_session
from app.models import User
from app.models.enums import UserRole
from app.schemas.auth import RegisterRequest, Token, UserRead
from app.services.auth_service import authenticate, create_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, session: Session = Depends(get_session)) -> User:
    """Open self-registration. Role is forced to VIEWER to prevent privilege escalation."""
    safe = data.model_copy(update={"role": UserRole.VIEWER})
    return create_user(session, safe)


@router.post(
    "/users",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def create_privileged_user(data: RegisterRequest, session: Session = Depends(get_session)) -> User:
    """Admin-only: create a user with an arbitrary role."""
    return create_user(session, data)


@router.post("/login", response_model=Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> Token:
    user = authenticate(session, form.username, form.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(subject=user.email, role=user.role, settings=settings)
    return Token(access_token=token)


@router.get("/me", response_model=UserRead)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
