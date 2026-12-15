from app.modules.competitive.connectors.base import (
    PlatformConnector,
    PlatformSyncBundle,
    validate_platform_handle,
)


class HackerRankConnector(PlatformConnector):
    """Authorized profile-linking & evidence-based connector for HackerRank (no scraping)."""

    platform_name = "HACKERRANK"
    supports_auto_sync = False

    def build_profile_url(self, handle: str) -> str:
        safe = validate_platform_handle(handle)
        return f"https://www.hackerrank.com/profile/{safe}"

    def fetch_sync_bundle(self, handle: str) -> PlatformSyncBundle:
        raise NotImplementedError(
            "HackerRank does not expose a public student profile sync API; "
            "use evidence-based manual achievement submissions."
        )
