from typing import Optional
from fastapi import APIRouter
from pydantic import BaseModel
import httpx
from app.config import settings
from app.services.circuit_breaker import circuit_breakers
from app.services.cache_manager import cache_manager

router = APIRouter(prefix="/api/v1/admin", tags=["Resilience Lab Admin"])

class ChaosConfigRequest(BaseModel):
    resident_index_failure: Optional[bool] = None
    resident_index_duplicates: Optional[bool] = None
    benefits_register_failure: Optional[bool] = None
    benefits_register_slow: Optional[bool] = None
    benefits_delay_seconds: Optional[float] = None
    reset_circuit_breakers: Optional[bool] = None
    clear_cache: Optional[bool] = None

@router.post("/chaos")
async def configure_chaos(req: ChaosConfigRequest):
    results = {}
    async with httpx.AsyncClient(timeout=3.0) as client:
        # 1. Resident Index Chaos Proxy
        if req.resident_index_failure is not None or req.resident_index_duplicates is not None:
            try:
                resp = await client.post(
                    f"{settings.RESIDENT_INDEX_URL}/admin/chaos",
                    params={
                        "simulate_failure": req.resident_index_failure,
                        "simulate_duplicates": req.resident_index_duplicates
                    }
                )
                results["resident_index_response"] = resp.json()
            except Exception as e:
                results["resident_index_error"] = str(e)

        # 2. Benefits Register Chaos Proxy
        if (
            req.benefits_register_failure is not None
            or req.benefits_register_slow is not None
            or req.benefits_delay_seconds is not None
        ):
            try:
                resp = await client.post(
                    f"{settings.BENEFITS_REGISTER_URL}/admin/chaos",
                    params={
                        "simulate_failure": req.benefits_register_failure,
                        "simulate_slow": req.benefits_register_slow,
                        "delay_seconds": req.benefits_delay_seconds
                    }
                )
                results["benefits_register_response"] = resp.json()
            except Exception as e:
                results["benefits_register_error"] = str(e)

    # 3. Circuit breaker reset
    if req.reset_circuit_breakers:
        for cb in circuit_breakers.values():
            cb.state = cb.state.__class__.CLOSED
            cb.failure_count = 0
        results["circuit_breakers"] = "Reset to CLOSED"

    # 4. Cache clear
    if req.clear_cache:
        cache_manager.clear()
        results["cache"] = "Cleared"

    return {"status": "success", "chaos_applied": results}
