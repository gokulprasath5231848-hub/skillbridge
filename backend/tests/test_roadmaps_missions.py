import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.modules.roadmaps.seed import TRACK_SEEDS
from app.modules.roadmaps.service import compute_daily_budget_minutes


def test_daily_budget_is_bounded_and_realistic() -> None:
    assert compute_daily_budget_minutes(1) == 20
    assert compute_daily_budget_minutes(7) == 60
    assert compute_daily_budget_minutes(10) == 86
    assert compute_daily_budget_minutes(80) == 120


def test_career_tracks_seed_includes_all_8_tracks() -> None:
    slugs = {t[0] for t in TRACK_SEEDS}
    assert slugs == {
        "software-engineer",
        "backend-developer",
        "frontend-developer",
        "full-stack-developer",
        "ai-ml-engineer",
        "data-engineer",
        "cybersecurity-engineer",
        "competitive-programmer",
    }


def test_roadmap_and_mission_endpoints_require_authentication() -> None:
    client = TestClient(app)
    sample_id = uuid.uuid4()
    assert client.get("/api/v1/roadmaps/tracks").status_code == 401
    assert client.get("/api/v1/roadmaps/me").status_code == 401
    assert client.get("/api/v1/missions/today").status_code == 401
    assert (
        client.post(
            f"/api/v1/missions/{sample_id}/complete",
            json={"actual_minutes": 25},
        ).status_code
        == 401
    )
    assert client.get("/api/v1/analytics/weekly").status_code == 401
