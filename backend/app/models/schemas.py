from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class Address(BaseModel):
    line: Optional[str] = None
    city: Optional[str] = None

class ResidentRecord(BaseModel):
    id: str
    first_name: str
    last_name: str
    date_of_birth: str
    address: Optional[Address] = None
    phone: Optional[str] = None
    program_status: Optional[str] = None
    last_contact: Optional[str] = None

class BenefitRecord(BaseModel):
    reference: str
    benefit_code: str
    benefit_name: Optional[str] = None
    status: Optional[str] = None
    award_date: Optional[str] = None
    review_due: Optional[str] = None
    monthly_amount: Optional[str] = None

class IdentityMatchResult(BaseModel):
    status: str  # "matched", "possible_match", "unmatched"
    confidence: float
    method: str
    reasons: List[str] = Field(default_factory=list)

class SourceDetail(BaseModel):
    status: str  # "available", "unavailable", "degraded"
    latency_ms: Optional[float] = None
    error: Optional[str] = None
    stale: bool = False
    circuit_state: Optional[str] = None

class SourcesStatus(BaseModel):
    resident_index: SourceDetail
    benefits_register: SourceDetail

class DataQuality(BaseModel):
    overall_confidence: float
    confidence_tier: str  # "HIGH CONFIDENCE", "PARTIAL DATA", "LOW CONFIDENCE"
    is_partial: bool
    is_stale: bool
    score_breakdown: Dict[str, Any] = Field(default_factory=dict)

class TraceStep(BaseModel):
    timestamp: str
    step: str
    detail: str
    duration_ms: Optional[float] = None

class DataLineageField(BaseModel):
    value: Any
    source: str
    retrieved_at: str
    status: str  # "Fresh", "Stale", "Calculated"
    confidence: float

class UnifiedResidentResponse(BaseModel):
    resident: Optional[ResidentRecord] = None
    benefits: Optional[BenefitRecord] = None
    identity_match: Optional[IdentityMatchResult] = None
    sources: SourcesStatus
    data_quality: DataQuality
    lineage: Dict[str, DataLineageField] = Field(default_factory=dict)
    trace: List[TraceStep] = Field(default_factory=list)

class ResidentSearchResultItem(BaseModel):
    resident: ResidentRecord
    benefits: Optional[BenefitRecord] = None
    identity_match: Optional[IdentityMatchResult] = None
    data_quality_score: float

class ResidentSearchResponse(BaseModel):
    query: str
    total: int
    results: List[ResidentSearchResultItem]
    sources_status: SourcesStatus
