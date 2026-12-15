import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.modules.dsa.lessons_seed import CORE_LESSONS
from app.modules.dsa.seed import CURRICULUM_SEED


def test_core_lessons_match_seeded_topics_and_have_all_sections() -> None:
    seeded_slugs = {t.slug for cat in CURRICULUM_SEED for t in cat.topics}
    assert len(CORE_LESSONS) == 20  # covers all 21 Phase 04 topics (BFS & DFS combined)

    for lesson in CORE_LESSONS:
        assert lesson.topic_slug in seeded_slugs
        assert len(lesson.objectives) >= 1
        assert len(lesson.visual_steps) >= 1
        assert lesson.cpp_code
        assert lesson.pseudocode
        assert lesson.time_complexity
        assert lesson.space_complexity
        difficulties = {p.difficulty for p in lesson.problems}
        assert difficulties == {"EASY", "MEDIUM", "HARD"}
        assert len(lesson.checkpoints) >= 2


def test_phase04_endpoints_require_authentication() -> None:
    client = TestClient(app)
    sample_id = uuid.uuid4()
    assert client.get(f"/api/v1/dsa/topics/{sample_id}/lessons").status_code == 401
    assert client.post(f"/api/v1/dsa/lessons/{sample_id}/progress").status_code == 401
    assert (
        client.post(
            f"/api/v1/dsa/problems/{sample_id}/attempt",
            json={"status": "SOLVED", "notes": ""},
        ).status_code
        == 401
    )
    assert (
        client.post(
            f"/api/v1/dsa/topics/{sample_id}/checkpoint",
            json={"answers": [0, 1]},
        ).status_code
        == 401
    )
    assert client.get("/api/v1/dsa/revision").status_code == 401
