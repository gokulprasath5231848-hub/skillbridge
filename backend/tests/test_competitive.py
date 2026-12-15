import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.modules.competitive.connectors.base import validate_platform_handle
from app.modules.competitive.connectors.codechef import CodeChefConnector
from app.modules.competitive.connectors.codeforces import CodeforcesConnector
from app.modules.competitive.connectors.hackerrank import HackerRankConnector


def test_ssrf_handle_validation_rejects_urls_and_traversal() -> None:
    assert validate_platform_handle("tourist") == "tourist"
    assert validate_platform_handle("cit_student-01.dev") == "cit_student-01.dev"

    for malicious in [
        "../admin",
        "http://169.254.169.254/latest",
        "tourist?foo=bar",
        "user/../../etc/passwd",
        "handle with space",
        "user@evil.com",
    ]:
        with pytest.raises(ValueError):
            validate_platform_handle(malicious)


def test_connectors_enforce_official_urls_and_no_unauthorized_scraping() -> None:
    cf = CodeforcesConnector()
    hr = HackerRankConnector()
    cc = CodeChefConnector()

    assert cf.supports_auto_sync is True
    assert cf.build_profile_url("tourist") == "https://codeforces.com/profile/tourist"

    assert hr.supports_auto_sync is False
    assert hr.build_profile_url("cit_dev") == "https://www.hackerrank.com/profile/cit_dev"
    with pytest.raises(NotImplementedError):
        hr.fetch_sync_bundle("cit_dev")

    assert cc.supports_auto_sync is False
    assert cc.build_profile_url("cit_dev") == "https://www.codechef.com/users/cit_dev"
    with pytest.raises(NotImplementedError):
        cc.fetch_sync_bundle("cit_dev")


def test_competitive_endpoints_require_authentication() -> None:
    client = TestClient(app)
    assert client.get("/api/v1/platforms").status_code == 401
    assert (
        client.post(
            "/api/v1/platforms/connect",
            json={"platform": "CODEFORCES", "handle": "tourist"},
        ).status_code
        == 401
    )
    assert client.get("/api/v1/competitive/summary").status_code == 401
    assert client.get("/api/v1/competitive/history").status_code == 401
