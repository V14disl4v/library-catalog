from fastapi import APIRouter
from sqlalchemy import text

from ...dependencies import DbSessionDep
from ..schemas.common import HealthCheckResponse

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "/",
    response_model=HealthCheckResponse,
    summary="Проверить состояние сервиса",
)
async def health_check(db: DbSessionDep) -> HealthCheckResponse:
    try:
        await db.execute(text("SELECT 1"))
        database_status = "connected"
    except Exception:
        database_status = "disconnected"

    return HealthCheckResponse(status="healthy", database=database_status)