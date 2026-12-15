from fastapi.testclient import TestClient

from app.main import app
from app.modules.analytics.schemas import DashboardAnalyticsOut


def test_dashboard_analytics_requires_authentication() -> None:
    client = TestClient(app)
    assert client.get("/api/v1/analytics/dashboard").status_code == 401


def test_dashboard_schema_includes_transparency_and_separate_cards() -> None:
    fields = set(DashboardAnalyticsOut.model_fields.keys())
    assert "platform_cards" in fields
    assert "rating_series" in fields
    assert "activity_heatmap" in fields
    assert "stage_mastery" in fields
    assert "data_sources_note" in fields
