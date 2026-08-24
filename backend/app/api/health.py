from fastapi import APIRouter
from app.services.source_health import source_health_tracker

router = APIRouter(prefix="/api/v1/system", tags=["System Observability"])

@router.get("/health")
async def get_system_health():
    return source_health_tracker.get_health_report()
