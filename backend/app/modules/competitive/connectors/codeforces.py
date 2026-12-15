from datetime import UTC, datetime

import httpx

from app.core.config import get_settings
from app.modules.competitive.connectors.base import (
    NormalizedContest,
    NormalizedSnapshot,
    NormalizedSubmission,
    PlatformConnector,
    PlatformSyncBundle,
    validate_platform_handle,
)


class CodeforcesConnector(PlatformConnector):
    """Official Codeforces public API connector (SSRF-allowlisted, bounded)."""

    platform_name = "CODEFORCES"
    supports_auto_sync = True
    ALLOWED_BASE_URL = "https://codeforces.com/api"

    def build_profile_url(self, handle: str) -> str:
        safe = validate_platform_handle(handle)
        return f"https://codeforces.com/profile/{safe}"

    def _get_json(
        self, client: httpx.Client, endpoint: str, params: dict[str, str | int]
    ) -> dict[str, object]:
        settings = get_settings()
        base = settings.codeforces_api_base_url.rstrip("/")
        if not base.startswith(self.ALLOWED_BASE_URL):
            raise ValueError("Codeforces base URL must match allowlisted official API.")

        response = client.get(f"{base}/{endpoint}", params=params)
        if len(response.content) > settings.codeforces_max_response_bytes:
            raise ValueError("Codeforces API response exceeded maximum allowed byte limit.")
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or payload.get("status") != "OK":
            comment = (
                payload.get("comment", "Unknown Codeforces API error")
                if isinstance(payload, dict)
                else "Invalid JSON"
            )
            raise ValueError(f"Codeforces API rejected request: {comment}")
        return payload

    def fetch_sync_bundle(self, handle: str) -> PlatformSyncBundle:
        safe_handle = validate_platform_handle(handle)
        settings = get_settings()
        now = datetime.now(UTC)

        with httpx.Client(
            timeout=settings.codeforces_timeout_seconds,
            follow_redirects=False,
            headers={"Accept": "application/json"},
        ) as client:
            info_data = self._get_json(client, "user.info", {"handles": safe_handle})
            user_list = info_data.get("result")
            if not isinstance(user_list, list) or not user_list:
                raise ValueError("Codeforces handle not found.")
            user_obj = user_list[0]

            rating_data = self._get_json(client, "user.rating", {"handle": safe_handle})
            status_data = self._get_json(
                client, "user.status", {"handle": safe_handle, "from": 1, "count": 100}
            )

        contests: list[NormalizedContest] = []
        raw_contests = rating_data.get("result") or []
        if isinstance(raw_contests, list):
            for c in raw_contests:
                if not isinstance(c, dict):
                    continue
                contests.append(
                    NormalizedContest(
                        external_contest_id=str(c.get("contestId", "")),
                        contest_name=str(c.get("contestName", "Contest"))[:255],
                        rank=int(c["rank"]) if c.get("rank") is not None else None,
                        old_rating=int(c["oldRating"]) if c.get("oldRating") is not None else None,
                        new_rating=int(c["newRating"]) if c.get("newRating") is not None else None,
                        contest_date=datetime.fromtimestamp(
                            int(c.get("ratingUpdateTimeSeconds", 0)), tz=UTC
                        ),
                    )
                )

        submissions: list[NormalizedSubmission] = []
        solved_keys: set[str] = set()
        raw_subs = status_data.get("result") or []
        if isinstance(raw_subs, list):
            for s in raw_subs:
                if not isinstance(s, dict):
                    continue
                prob = s.get("problem") if isinstance(s.get("problem"), dict) else {}
                contest_id = prob.get("contestId")
                index = prob.get("index", "")
                p_name = str(prob.get("name", "Problem"))[:200]
                verdict = str(s.get("verdict", "UNKNOWN"))
                if verdict == "OK":
                    solved_keys.add(f"{contest_id}-{index}-{p_name}")
                p_url = (
                    f"https://codeforces.com/contest/{contest_id}/problem/{index}"
                    if contest_id and index
                    else None
                )
                tags = [str(t) for t in (prob.get("tags") or [])]
                submissions.append(
                    NormalizedSubmission(
                        external_submission_id=str(s.get("id", "")),
                        problem_name=p_name,
                        problem_url=p_url,
                        tags=tags,
                        verdict=verdict,
                        language=str(s.get("programmingLanguage", ""))[:64],
                        submitted_at=datetime.fromtimestamp(
                            int(s.get("creationTimeSeconds", 0)), tz=UTC
                        ),
                    )
                )

        snapshot = NormalizedSnapshot(
            current_rating=int(user_obj["rating"]) if user_obj.get("rating") is not None else None,
            max_rating=int(user_obj["maxRating"])
            if user_obj.get("maxRating") is not None
            else None,
            rank_label=str(user_obj.get("rank")) if user_obj.get("rank") else None,
            problems_solved_count=len(solved_keys),
            source_type="AUTO_SYNC",
            retrieved_at=now,
        )

        return PlatformSyncBundle(
            platform=self.platform_name,
            handle=safe_handle,
            profile_url=self.build_profile_url(safe_handle),
            verification_method="API_VERIFIED",
            snapshot=snapshot,
            submissions=submissions,
            contests=contests,
        )
