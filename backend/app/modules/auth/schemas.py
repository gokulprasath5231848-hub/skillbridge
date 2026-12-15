import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RegisterRequest(StrictModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    full_name: str = Field(min_length=2, max_length=120)
    department: str | None = Field(default=None, max_length=100)
    academic_year: int | None = Field(default=None, ge=1, le=5)
    semester: int | None = Field(default=None, ge=1, le=10)
    preferred_language: str = Field(default="cpp", pattern="^(cpp|java|python)$")
    career_interest: str | None = Field(default=None, max_length=100)
    weekly_study_hours: int = Field(default=10, ge=1, le=80)


class LoginRequest(StrictModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class MfaVerifyRequest(StrictModel):
    code: str = Field(min_length=6, max_length=6, pattern=r"^\d{6}$")


class ForgotPasswordRequest(StrictModel):
    email: EmailStr


class ResetPasswordRequest(StrictModel):
    token: str = Field(min_length=16, max_length=256)
    new_password: str = Field(min_length=10, max_length=128)


class VerifyEmailRequest(StrictModel):
    token: str = Field(min_length=16, max_length=256)


class ProfileUpdateRequest(StrictModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    department: str | None = Field(default=None, max_length=100)
    academic_year: int | None = Field(default=None, ge=1, le=5)
    semester: int | None = Field(default=None, ge=1, le=10)
    preferred_language: str | None = Field(default=None, pattern="^(cpp|java|python)$")
    career_interest: str | None = Field(default=None, max_length=100)
    weekly_study_hours: int | None = Field(default=None, ge=1, le=80)
    learning_preferences: dict[str, object] | None = None
    privacy_settings: dict[str, object] | None = None


class StudentProfileOut(BaseModel):
    full_name: str
    department: str | None
    academic_year: int | None
    semester: int | None
    preferred_language: str
    career_interest: str | None
    weekly_study_hours: int
    learning_preferences: dict[str, object]
    privacy_settings: dict[str, object]


class UserMeOut(BaseModel):
    id: uuid.UUID
    email: EmailStr
    role: str
    is_active: bool
    email_verified_at: datetime | None
    mfa_enabled: bool
    mfa_verified: bool
    profile: StudentProfileOut | None


class AuthActionOut(BaseModel):
    message: str
    mfa_required: bool = False
    csrf_token: str | None = None
    role: str | None = None


class MfaEnrollOut(BaseModel):
    secret: str
    otpauth_uri: str


class RoleUpdateRequest(StrictModel):
    role_name: str = Field(pattern="^(STUDENT|ADMIN|MENTOR|INSTRUCTOR)$")
