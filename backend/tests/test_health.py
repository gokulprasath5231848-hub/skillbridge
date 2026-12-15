from collections.abc import Generator

from fastapi.testclient import TestClient

from app.core.database import get_db
from app.main import app


class FakeHealthySession:
    def execute(self, *_args: object, **_kwargs: object) -> "FakeResult":
        return FakeResult(1)


class FakeResult:
    def __init__(self, value: int) -> None:
        self._value = value

    def scalar(self) -> int:
        return self._value


class FakeBrokenSession:
    def execute(self, *_args: object, **_kwargs: object) -> None:
        raise RuntimeError("DB unreachable")


def override_healthy_db() -> Generator[FakeHealthySession, None, None]:
    yield FakeHealthySession()


def override_broken_db() -> Generator[FakeBrokenSession, None, None]:
    yield FakeBrokenSession()


def test_health_check_ok() -> None:
    app.dependency_overrides[get_db] = override_healthy_db
    try:
        client = TestClient(app)
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        payload = response.json()
        assert payload["status"] == "ok"
        assert payload["database"] == "connected"
        assert response.headers["x-content-type-options"] == "nosniff"
        assert response.headers["x-frame-options"] == "DENY"
    finally:
        app.dependency_overrides.clear()


def test_health_check_db_failure() -> None:
    app.dependency_overrides[get_db] = override_broken_db
    try:
        client = TestClient(app)
        response = client.get("/api/v1/health")
        assert response.status_code == 503
    finally:
        app.dependency_overrides.clear()
