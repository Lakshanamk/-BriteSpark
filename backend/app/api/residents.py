from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.services.aggregation import aggregation_service
from app.models.schemas import UnifiedResidentResponse, ResidentSearchResponse

router = APIRouter(prefix="/api/v1/residents", tags=["Residents Integration"])

@router.get("/search", response_model=ResidentSearchResponse)
async def search_residents(
    q: Optional[str] = Query(None, description="General search query (name, DOB, ID, reference)"),
    name: Optional[str] = Query(None, description="First or last name"),
    dob: Optional[str] = Query(None, description="Date of birth YYYY-MM-DD")
):
    query_term = q or name or dob or ""
    if not query_term.strip():
        raise HTTPException(status_code=400, detail="Search query parameter 'q', 'name', or 'dob' is required")
    return await aggregation_service.search_residents(query_term)

@router.get("/{resident_id}", response_model=UnifiedResidentResponse)
async def get_unified_resident(resident_id: str):
    return await aggregation_service.get_unified_resident(resident_id)
