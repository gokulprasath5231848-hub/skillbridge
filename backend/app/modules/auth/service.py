import uuid
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.modules.auth.models import (
    AuditEvent,
    EmailVerificationToken,
    PasswordResetToken,
    Role,
    StudentProfile,
    User,
    UserSession,
)
from app.modules.auth.schemas import RegisterRequest
from app.modules.auth.security import (
    EMAIL_VERIFY_TTL_HOURS,
    RESET_TOKEN_TTL_MINUTES,
    SESSION_TTL_HOURS,
    generate_token,
    hash_password,
    hash_token,
    verify_password,
)


def ensure_default_roles(db: Session) -> dict[str, Role]:
    """Ensure core RBAC roles exist in the database."""
    role_defs = {
        "STUDENT": "Default engineering student role",
        "ADMIN": "Platform and curriculum administrator (MFA required)",
        "MENTOR": "Future senior/industry mentor role",
        "INSTRUCTOR": "Future faculty instructor role",
    }
    existing = {r.name: r for r in db.scalars(select(Role)).all()}
    created = False
    for name, desc in role_defs.items():
        if name not in existing:
            role = Role(name=name, description=desc)
            db.add(role)
            existing[name] = role
            created = True
    if created:
        db.flush()
    return existing


def record_audit_event(
    db: Session,
    event_type: str,
    actor_user_id: uuid.UUID | None = None,
    target_type: str | None = None,
    target_id: str | None = None,
    ip_address: str | None = None,
    details: dict[str, object] | None = None,
) -> None:
    """Persist a security or administrative audit event (never store secrets)."""
    event = AuditEvent(
        actor_user_id=actor_user_id,
        event_type=event_type,
        target_type=target_type,
        target_id=target_id,
        ip_address=ip_address,
        details=details or {},
    )
    db.add(event)


def register_student(
    db: Session,
    payload: RegisterRequest,
    ip_address: str | None,
) -> tuple[User, str]:
    """Register a new STUDENT account. Role is always hardcoded to STUDENT."""
    roles = ensure_default_roles(db)
    normalized_email = payload.email.lower().strip()

    existing = db.scalar(select(User).where(User.email == normalized_email))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=normalized_email,
        password_hash=hash_password(payload.password),
        role_id=roles["STUDENT"].id,
        is_active=True,
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(
        user_id=user.id,
        full_name=payload.full_name.strip(),
        department=payload.department.strip() if payload.department else None,
        academic_year=payload.academic_year,
        semester=payload.semester,
        preferred_language=payload.preferred_language,
        career_interest=payload.career_interest.strip() if payload.career_interest else None,
        weekly_study_hours=payload.weekly_study_hours,
        learning_preferences={},
        privacy_settings={"profile_visibility": "private"},
    )
    db.add(profile)

    raw_verify_token = generate_token()
    db.add(
        EmailVerificationToken(
            user_id=user.id,
            token_hash=hash_token(raw_verify_token),
            expires_at=datetime.now(UTC) + timedelta(hours=EMAIL_VERIFY_TTL_HOURS),
        )
    )
    record_audit_event(
        db,
        event_type="auth.register",
        actor_user_id=user.id,
        target_type="user",
        target_id=str(user.id),
        ip_address=ip_address,
        details={"role": "STUDENT"},
    )
    db.commit()
    db.refresh(user)
    return user, raw_verify_token


def authenticate_user(
    db: Session,
    email: str,
    password: str,
    ip_address: str | None,
) -> User:
    """Verify email/password with Argon2id and enforce lockout after repeated failures."""
    normalized_email = email.lower().strip()
    user = db.scalar(select(User).where(User.email == normalized_email, User.deleted_at.is_(None)))
    now = datetime.now(UTC)

    if user is None or not user.is_active:
        record_audit_event(
            db,
            event_type="auth.login_failed",
            ip_address=ip_address,
            details={"reason": "unknown_or_inactive"},
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if user.locked_until is not None and user.locked_until > now:
        raise HTTPException(
            status_code=status.HTTP_423_LOCKED,
            detail="Account temporarily locked due to repeated failed login attempts.",
        )

    if not verify_password(password, user.password_hash):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= 5:
            user.locked_until = now + timedelta(minutes=15)
        record_audit_event(
            db,
            event_type="auth.login_failed",
            actor_user_id=user.id,
            ip_address=ip_address,
            details={"attempts": user.failed_login_attempts},
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    user.failed_login_attempts = 0
    user.locked_until = None
    record_audit_event(
        db,
        event_type="auth.login_succeeded",
        actor_user_id=user.id,
        ip_address=ip_address,
    )
    db.flush()
    return user


def create_user_session(
    db: Session,
    user: User,
    mfa_verified: bool,
    ip_address: str | None,
    user_agent: str | None,
) -> tuple[UserSession, str, str]:
    """Create a new server-managed session and return (session, raw_session_token, raw_csrf)."""
    raw_session_token = generate_token()
    raw_csrf_token = generate_token()
    session = UserSession(
        user_id=user.id,
        token_hash=hash_token(raw_session_token),
        csrf_token_hash=hash_token(raw_csrf_token),
        mfa_verified=mfa_verified,
        ip_address=ip_address,
        user_agent=(user_agent or "")[:255] or None,
        expires_at=datetime.now(UTC) + timedelta(hours=SESSION_TTL_HOURS),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session, raw_session_token, raw_csrf_token


def revoke_all_user_sessions(db: Session, user_id: uuid.UUID) -> None:
    """Revoke every active session for a user (used on password reset)."""
    now = datetime.now(UTC)
    db.execute(
        update(UserSession)
        .where(UserSession.user_id == user_id, UserSession.revoked_at.is_(None))
        .values(revoked_at=now)
    )


def create_password_reset_token(
    db: Session,
    email: str,
    ip_address: str | None,
) -> str | None:
    """Create a short-lived single-use reset token if user exists."""
    normalized_email = email.lower().strip()
    user = db.scalar(select(User).where(User.email == normalized_email, User.deleted_at.is_(None)))
    if user is None or not user.is_active:
        return None

    raw_token = generate_token()
    db.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=hash_token(raw_token),
            expires_at=datetime.now(UTC) + timedelta(minutes=RESET_TOKEN_TTL_MINUTES),
        )
    )
    record_audit_event(
        db,
        event_type="auth.password_reset_requested",
        actor_user_id=user.id,
        ip_address=ip_address,
    )
    db.commit()
    return raw_token


def reset_password_with_token(
    db: Session,
    raw_token: str,
    new_password: str,
    ip_address: str | None,
) -> None:
    now = datetime.now(UTC)
    record = db.scalar(
        select(PasswordResetToken).where(PasswordResetToken.token_hash == hash_token(raw_token))
    )
    if record is None or record.used_at is not None or record.expires_at <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token.",
        )

    user = db.scalar(select(User).where(User.id == record.user_id, User.deleted_at.is_(None)))
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token.",
        )

    user.password_hash = hash_password(new_password)
    record.used_at = now
    revoke_all_user_sessions(db, user.id)
    record_audit_event(
        db,
        event_type="auth.password_reset_completed",
        actor_user_id=user.id,
        ip_address=ip_address,
    )
    db.commit()


def verify_email_with_token(db: Session, raw_token: str, ip_address: str | None) -> None:
    now = datetime.now(UTC)
    record = db.scalar(
        select(EmailVerificationToken).where(
            EmailVerificationToken.token_hash == hash_token(raw_token)
        )
    )
    if record is None or record.used_at is not None or record.expires_at <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token.",
        )

    user = db.scalar(select(User).where(User.id == record.user_id, User.deleted_at.is_(None)))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token.",
        )

    user.email_verified_at = now
    record.used_at = now
    record_audit_event(
        db,
        event_type="auth.email_verified",
        actor_user_id=user.id,
        ip_address=ip_address,
    )
    db.commit()
