import uuid
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.main import app
from app.modules.admin.schemas import AdminUserOut, AnonymizedCohortAnalyticsOut
from app.modules.auth.dependencies import require_admin_with_mfa


def test_admin_schemas_exclude_secrets_and_pii() -> None:
    user_fields = set(AdminUserOut.model_fields.keys())
    assert "password_hash" not in user_fields
    assert "mfa_secret" not in user_fields

    cohort_fields = set(AnonymizedCohortAnalyticsOut.model_fields.keys())
    assert "emails" not in cohort_fields
    assert "students" not in cohort_fields


def test_require_admin_with_mfa_enforces_role_and_mfa() -> None:
    student_session = SimpleNamespace(
        user=SimpleNamespace(role=SimpleNamespace(name="STUDENT")),
        mfa_verified=True,
    )
    with pytest.raises(HTTPException) as exc1:
        require_admin_with_mfa(student_session)  # type: ignore[arg-type]
    assert exc1.value.status_code == 403

    unverified_admin_session = SimpleNamespace(
        user=SimpleNamespace(role=SimpleNamespace(name="ADMIN")),
        mfa_verified=False,
    )
    with pytest.raises(HTTPException) as exc2:
        require_admin_with_mfa(unverified_admin_session)  # type: ignore[arg-type]
    assert exc2.value.status_code == 403

    verified_admin = SimpleNamespace(role=SimpleNamespace(name="ADMIN"))
    verified_session = SimpleNamespace(user=verified_admin, mfa_verified=True)
    assert require_admin_with_mfa(verified_session) is verified_admin  # type: ignore[arg-type]


def test_admin_endpoints_require_authentication() -> None:
    client = TestClient(app)
    sample_id = uuid.uuid4()
    assert client.get("/api/v1/admin/users").status_code == 401
    assert (
        client.patch(
            f"/api/v1/admin/users/{sample_id}/status", json={"is_active": False}
        ).status_code
        == 401
    )
    assert client.get("/api/v1/admin/dsa/resources").status_code == 401
    assert client.get("/api/v1/admin/assessments").status_code == 401
    assert client.get("/api/v1/admin/analytics/cohort").status_code == 401
