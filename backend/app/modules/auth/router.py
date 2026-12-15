from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.modules.auth.dependencies import (
    get_current_session,
    get_current_user,
    require_csrf,
)
from app.modules.auth.models import User, UserSession
from app.modules.auth.schemas import (
    AuthActionOut,
    ForgotPasswordRequest,
    LoginRequest,
    MfaEnrollOut,
    MfaVerifyRequest,
    RegisterRequest,
    ResetPasswordRequest,
    VerifyEmailRequest,
)
from app.modules.auth.security import (
    SESSION_COOKIE_NAME,
    SESSION_TTL_HOURS,
    generate_token,
    generate_totp_secret,
    hash_token,
    rate_limit_auth,
    verify_totp,
)
from app.modules.auth.service import (
    authenticate_user,
    create_password_reset_token,
    create_user_session,
    record_audit_event,
    register_student,
    reset_password_with_token,
    verify_email_with_token,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _set_session_cookie(response: Response, raw_token: str) -> None:
    settings = get_settings()
    is_secure = settings.app_env in {"staging", "production"}
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=is_secure,
        samesite="lax",
        max_age=SESSION_TTL_HOURS * 3600,
        path="/",
    )


@router.get("/csrf", response_model=AuthActionOut)
def refresh_csrf(
    session: Annotated[UserSession, Depends(get_current_session)],
    db: Annotated[Session, Depends(get_db)],
) -> AuthActionOut:
    """Rotate and return a fresh CSRF token bound to the active session."""
    raw_csrf = generate_token()
    session.csrf_token_hash = hash_token(raw_csrf)
    db.commit()
    return AuthActionOut(
        message="CSRF token issued.",
        mfa_required=not session.mfa_verified,
        csrf_token=raw_csrf,
        role=session.user.role.name,
    )


@router.post(
    "/register",
    response_model=AuthActionOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_auth)],
)
def register(
    payload: RegisterRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> AuthActionOut:
    ip_address = request.client.host if request.client else None
    register_student(db, payload, ip_address)
    return AuthActionOut(message="Registration successful. Please log in.", role="STUDENT")


@router.post(
    "/login",
    response_model=AuthActionOut,
    dependencies=[Depends(rate_limit_auth)],
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
) -> AuthActionOut:
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    user = authenticate_user(db, payload.email, payload.password, ip_address)

    mfa_required = user.role.name == "ADMIN" and user.mfa_enabled
    _, raw_session_token, raw_csrf = create_user_session(
        db=db,
        user=user,
        mfa_verified=not mfa_required,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    _set_session_cookie(response, raw_session_token)
    return AuthActionOut(
        message="MFA verification required." if mfa_required else "Login successful.",
        mfa_required=mfa_required,
        csrf_token=raw_csrf,
        role=user.role.name,
    )


@router.post("/mfa/enroll", response_model=MfaEnrollOut)
def enroll_mfa(
    session: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> MfaEnrollOut:
    """Generate a TOTP secret for an administrator (activates on first verified code)."""
    if user.role.name != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can enroll in admin MFA.",
        )
    secret = generate_totp_secret()
    user.mfa_secret = secret
    db.commit()
    uri = f"otpauth://totp/CIT%20SkillBridge:{user.email}?secret={secret}&issuer=CIT%20SkillBridge"
    return MfaEnrollOut(secret=secret, otpauth_uri=uri)


@router.post(
    "/mfa/verify",
    response_model=AuthActionOut,
    dependencies=[Depends(rate_limit_auth)],
)
def verify_mfa(
    payload: MfaVerifyRequest,
    request: Request,
    response: Response,
    session: Annotated[UserSession, Depends(require_csrf)],
    db: Annotated[Session, Depends(get_db)],
) -> AuthActionOut:
    """Verify TOTP code, rotate session token, and mark session MFA-verified."""
    user = session.user
    if not user.mfa_secret or not verify_totp(user.mfa_secret, payload.code):
        record_audit_event(
            db,
            event_type="auth.mfa_failed",
            actor_user_id=user.id,
            ip_address=request.client.host if request.client else None,
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid MFA verification code.",
        )

    user.mfa_enabled = True
    session.revoked_at = datetime.now(UTC)
    db.flush()

    _, new_raw_session, new_raw_csrf = create_user_session(
        db=db,
        user=user,
        mfa_verified=True,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    _set_session_cookie(response, new_raw_session)
    return AuthActionOut(
        message="MFA verified.",
        mfa_required=False,
        csrf_token=new_raw_csrf,
        role=user.role.name,
    )


@router.post("/logout", response_model=AuthActionOut)
def logout(
    request: Request,
    response: Response,
    session: Annotated[UserSession, Depends(require_csrf)],
    db: Annotated[Session, Depends(get_db)],
) -> AuthActionOut:
    session.revoked_at = datetime.now(UTC)
    record_audit_event(
        db,
        event_type="auth.logout",
        actor_user_id=session.user_id,
        ip_address=request.client.host if request.client else None,
    )
    db.commit()
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    return AuthActionOut(message="Logged out successfully.")


@router.post(
    "/forgot-password",
    response_model=AuthActionOut,
    dependencies=[Depends(rate_limit_auth)],
)
def forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> AuthActionOut:
    ip_address = request.client.host if request.client else None
    create_password_reset_token(db, payload.email, ip_address)
    return AuthActionOut(
        message="If an account exists for that email, a password reset link has been issued."
    )


@router.post(
    "/reset-password",
    response_model=AuthActionOut,
    dependencies=[Depends(rate_limit_auth)],
)
def reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> AuthActionOut:
    ip_address = request.client.host if request.client else None
    reset_password_with_token(db, payload.token, payload.new_password, ip_address)
    return AuthActionOut(message="Password has been reset. Please log in with your new password.")


@router.post(
    "/verify-email",
    response_model=AuthActionOut,
    dependencies=[Depends(rate_limit_auth)],
)
def verify_email(
    payload: VerifyEmailRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
) -> AuthActionOut:
    ip_address = request.client.host if request.client else None
    verify_email_with_token(db, payload.token, ip_address)
    return AuthActionOut(message="Email verified successfully.")
