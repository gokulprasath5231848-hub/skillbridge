from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.modules.auth.models import User, UserSession
from app.modules.auth.security import (
    SESSION_COOKIE_NAME,
    constant_time_equals,
    hash_token,
)


def get_current_session(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> UserSession:
    """Resolve and validate the server-managed session from the HttpOnly cookie."""
    raw_token = request.cookies.get(SESSION_COOKIE_NAME)
    if not raw_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    session = db.scalar(
        select(UserSession)
        .options(joinedload(UserSession.user).joinedload(User.role))
        .where(UserSession.token_hash == hash_token(raw_token))
    )
    now = datetime.now(UTC)
    if (
        session is None
        or session.revoked_at is not None
        or session.expires_at <= now
        or session.user is None
        or not session.user.is_active
        or session.user.deleted_at is not None
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session.",
        )
    return session


def get_current_user(
    session: Annotated[UserSession, Depends(get_current_session)],
) -> User:
    """Return the authenticated user derived strictly from the server session."""
    return session.user


def require_csrf(
    session: Annotated[UserSession, Depends(get_current_session)],
    x_csrf_token: Annotated[str | None, Header(alias="X-CSRF-Token")] = None,
) -> UserSession:
    """Enforce synchronizer CSRF token validation on state-changing cookie requests."""
    if not x_csrf_token or not constant_time_equals(
        hash_token(x_csrf_token), session.csrf_token_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing CSRF token.",
        )
    return session


def require_admin_with_mfa(
    session: Annotated[UserSession, Depends(get_current_session)],
) -> User:
    """Enforce ADMIN role AND verified MFA session state."""
    user = session.user
    if user.role.name != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator privileges required.",
        )
    if not session.mfa_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator MFA verification required.",
        )
    return user
