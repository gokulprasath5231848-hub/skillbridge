import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime

HANDLE_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")


def validate_platform_handle(handle: str) -> str:
    """Validate an external platform handle against a strict SSRF-safe allowlist."""
    cleaned = handle.strip()
    if not HANDLE_PATTERN.fullmatch(cleaned) or ".." in cleaned:
        raise ValueError(
            "Handle must be 1-64 characters of letters, digits, '.', '_', or '-' only."
        )
    return cleaned


@dataclass(frozen=True)
class NormalizedSnapshot:
    current_rating: int | None
    max_rating: int | None
    rank_label: str | None
    problems_solved_count: int
    source_type: str
    retrieved_at: datetime


@dataclass(frozen=True)
class NormalizedSubmission:
    external_submission_id: str
    problem_name: str
    problem_url: str | None
    tags: list[str]
    verdict: str
    language: str
    submitted_at: datetime
    source_type: str = "AUTO_SYNC"


@dataclass(frozen=True)
class NormalizedContest:
    external_contest_id: str
    contest_name: str
    rank: int | None
    old_rating: int | None
    new_rating: int | None
    contest_date: datetime


@dataclass(frozen=True)
class PlatformSyncBundle:
    platform: str
    handle: str
    profile_url: str
    verification_method: str
    snapshot: NormalizedSnapshot
    submissions: list[NormalizedSubmission] = field(default_factory=list)
    contests: list[NormalizedContest] = field(default_factory=list)


class PlatformConnector(ABC):
    platform_name: str
    supports_auto_sync: bool = False

    @abstractmethod
    def build_profile_url(self, handle: str) -> str:
        """Return the canonical public profile URL for a validated handle."""

    @abstractmethod
    def fetch_sync_bundle(self, handle: str) -> PlatformSyncBundle:
        """Fetch authorized platform data into normalized internal structures."""
