from app.modules.competitive.connectors.base import (
    PlatformConnector,
    PlatformSyncBundle,
    validate_platform_handle,
)


class CodeChefConnector(PlatformConnector):
    """Authorized profile-linking & evidence-based connector for CodeChef (no scraping)."""

    platform_name = "CODECHEF"
    supports_auto_sync = False

    def build_profile_url(self, handle: str) -> str:
        safe = validate_platform_handle(handle)
        return f"https://www.codechef.com/users/{safe}"

    def fetch_sync_bundle(self, handle: str) -> PlatformSyncBundle:
        raise NotImplementedError(
            "CodeChef automated scraping is prohibited; "
            "use verified profile linking and evidence-based submissions."
        )
