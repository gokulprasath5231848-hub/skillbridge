import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, require_csrf
from app.modules.auth.models import User, UserSession
from app.modules.auth.security import rate_limit_auth
from app.modules.competitive.schemas import (
    AchievementOut,
    CodingGoalIn,
    CodingGoalOut,
    CompetitiveHistoryOut,
    CompetitiveSummaryOut,
    ManualEvidenceIn,
    PlatformAccountOut,
    PlatformConnectIn,
    SupportedPlatformOut,
)
from app.modules.competitive.service import (
    connect_platform_account,
    create_coding_goal,
    delete_platform_account,
    enqueue_platform_sync,
    get_competitive_history,
    get_competitive_summary,
    list_competitive_accounts,
    list_supported_platforms,
    submit_manual_evidence,
)

router = APIRouter(tags=["competitive"])


@router.get("/platforms", response_model=list[SupportedPlatformOut])
def get_platforms(
    _user: Annotated[User, Depends(get_current_user)],
) -> list[SupportedPlatformOut]:
    return list_supported_platforms()


@router.post(
    "/platforms/connect",
    response_model=PlatformAccountOut,
    dependencies=[Depends(rate_limit_auth)],
)
def connect_platform(
    payload: PlatformConnectIn,
    request: Request,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> PlatformAccountOut:
    return connect_platform_account(
        db=db,
        user_id=user.id,
        payload=payload,
        ip_address=request.client.host if request.client else None,
    )


@router.delete("/platforms/{account_id}", status_code=status.HTTP_200_OK)
def disconnect_platform(
    account_id: uuid.UUID,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    delete_platform_account(db, user.id, account_id)
    return {"message": "Platform account unlinked."}


@router.post(
    "/platforms/{account_id}/sync",
    dependencies=[Depends(rate_limit_auth)],
)
def sync_platform(
    account_id: uuid.UUID,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    return enqueue_platform_sync(db, user.id, account_id)


@router.post("/competitive/evidence", response_model=AchievementOut)
def add_evidence(
    payload: ManualEvidenceIn,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> AchievementOut:
    return submit_manual_evidence(db, user.id, payload)


@router.get("/competitive/summary", response_model=CompetitiveSummaryOut)
def competitive_summary(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> CompetitiveSummaryOut:
    return get_competitive_summary(db, user.id)


@router.get("/competitive/history", response_model=CompetitiveHistoryOut)
def competitive_history(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> CompetitiveHistoryOut:
    return get_competitive_history(db, user.id)


@router.get("/competitive/accounts", response_model=list[PlatformAccountOut])
def competitive_accounts(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> list[PlatformAccountOut]:
    return list_competitive_accounts(db, user.id)


@router.post("/competitive/goals", response_model=CodingGoalOut)
def add_coding_goal(
    payload: CodingGoalIn,
    _csrf: Annotated[UserSession, Depends(require_csrf)],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> CodingGoalOut:
    return create_coding_goal(db, user.id, payload)
