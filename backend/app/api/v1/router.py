from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import check_db_connection, get_db
from app.modules.admin.router import router as admin_router
from app.modules.analytics.router import router as analytics_router
from app.modules.assessments.router import router as assessments_router
from app.modules.auth.router import router as auth_router
from app.modules.competitive.router import router as competitive_router
from app.modules.dsa.router import router as dsa_router
from app.modules.roadmaps.router import router as roadmaps_router
from app.modules.students.router import router as students_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(students_router)
api_router.include_router(dsa_router)
api_router.include_router(assessments_router)
api_router.include_router(roadmaps_router)
api_router.include_router(competitive_router)
api_router.include_router(analytics_router)
api_router.include_router(admin_router)


class HealthResponse(BaseModel):
    status: str
    service: str
    environment: str
    database: str


@api_router.get("/health", response_model=HealthResponse, tags=["system"])
def health_check(db: Annotated[Session, Depends(get_db)]) -> HealthResponse:
    """Verify API liveness and PostgreSQL database connectivity."""
    settings = get_settings()
    try:
        db_ok = check_db_connection(db)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connectivity check failed.",
        ) from exc

    if not db_ok:
        raise HTTPException(status_code=503, detail="Database returned unexpected result.")

    return HealthResponse(
        status="ok",
        service=settings.app_name,
        environment=settings.app_env,
        database="connected",
    )
