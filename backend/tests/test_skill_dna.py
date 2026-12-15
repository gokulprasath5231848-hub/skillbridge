import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.modules.assessments.schemas import QuestionStudentOut
from app.modules.assessments.seed import DIAGNOSTIC_QUESTIONS, SKILL_SEEDS
from app.modules.assessments.service import _classify_status


def test_question_student_schema_never_exposes_answers() -> None:
    fields = set(QuestionStudentOut.model_fields.keys())
    assert "correct_answer" not in fields
    assert "explanation" not in fields


def test_diagnostic_seed_covers_all_11_skills_and_6_question_types() -> None:
    assert len(SKILL_SEEDS) == 11
    skill_slugs = {s.slug for s in SKILL_SEEDS}
    covered_skills = {q.skill_slug for q in DIAGNOSTIC_QUESTIONS}
    assert skill_slugs == covered_skills

    q_types = {q.question_type for q in DIAGNOSTIC_QUESTIONS}
    assert q_types == {
        "MCQ",
        "OUTPUT_PREDICTION",
        "CONCEPTUAL",
        "CODE_TRACING",
        "ALGORITHM_SELECTION",
        "PROBLEM_SOLVING",
    }


def test_skill_status_classification_thresholds() -> None:
    assert _classify_status(0) == "WEAK"
    assert _classify_status(49) == "WEAK"
    assert _classify_status(50) == "DEVELOPING"
    assert _classify_status(79) == "DEVELOPING"
    assert _classify_status(80) == "STRONG"
    assert _classify_status(100) == "STRONG"


def test_skill_dna_endpoints_require_authentication() -> None:
    client = TestClient(app)
    sample_id = uuid.uuid4()
    assert client.get("/api/v1/assessments").status_code == 401
    assert client.post(f"/api/v1/assessments/{sample_id}/start").status_code == 401
    assert (
        client.post(f"/api/v1/attempts/{sample_id}/submit", json={"responses": []}).status_code
        == 401
    )
    assert client.get("/api/v1/skills/me").status_code == 401
    assert client.post("/api/v1/admin/assessments", json={}).status_code == 401
