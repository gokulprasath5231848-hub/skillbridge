import uuid
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import app
from app.modules.assessments.schemas import AttemptSubmitIn
from app.modules.assessments.service import submit_assessment_attempt
from app.modules.competitive.service import delete_platform_account, enqueue_platform_sync
from app.modules.roadmaps.schemas import MissionCompleteIn
from app.modules.roadmaps.service import complete_daily_mission


class _SingleRowFakeDb:
    """Returns a resource owned by Student B while Student A attempts access."""

    def __init__(self, row: object) -> None:
        self._row = row

    def scalar(self, *_args: object, **_kwargs: object) -> object:
        return self._row


def test_cross_student_idor_blocked_for_attempts_missions_and_platforms() -> None:
    student_a = uuid.uuid4()
    student_b = uuid.uuid4()

    # Student A cannot submit Student B's assessment attempt
    attempt_b = SimpleNamespace(id=uuid.uuid4(), user_id=student_b, status="IN_PROGRESS")
    with pytest.raises(HTTPException) as exc1:
        submit_assessment_attempt(
            _SingleRowFakeDb(attempt_b),  # type: ignore[arg-type]
            student_a,
            attempt_b.id,
            AttemptSubmitIn(responses=[]),  # type: ignore[arg-type]
        )
    assert exc1.value.status_code == 404

    # Student A cannot complete Student B's daily mission
    mission_b = SimpleNamespace(id=uuid.uuid4(), user_id=student_b, status="PENDING")
    with pytest.raises(HTTPException) as exc2:
        complete_daily_mission(
            _SingleRowFakeDb(mission_b),  # type: ignore[arg-type]
            student_a,
            mission_b.id,
            MissionCompleteIn(actual_minutes=20),
        )
    assert exc2.value.status_code == 404

    # Student A cannot delete or sync Student B's platform account
    acc_b = SimpleNamespace(id=uuid.uuid4(), user_id=student_b, platform="CODEFORCES")
    with pytest.raises(HTTPException) as exc3:
        delete_platform_account(
            _SingleRowFakeDb(acc_b),  # type: ignore[arg-type]
            student_a,
            acc_b.id,
        )
    assert exc3.value.status_code == 404

    with pytest.raises(HTTPException) as exc4:
        enqueue_platform_sync(
            _SingleRowFakeDb(acc_b),  # type: ignore[arg-type]
            student_a,
            acc_b.id,
        )
    assert exc4.value.status_code == 404


def test_request_size_limit_rejects_oversized_payload() -> None:
    client = TestClient(app)
    res = client.post(
        "/api/v1/auth/login",
        headers={"Content-Length": str(2 * 1024 * 1024)},
        content=b"{}",
    )
    assert res.status_code == 413


def test_production_mode_requires_strong_session_and_csrf_secrets() -> None:
    prod_settings = Settings(app_env="production", session_secret_key="short", csrf_secret_key="x")
    with pytest.raises(RuntimeError):
        prod_settings.validate_production_secrets()
