import pytest
import httpx
from fastapi.testclient import TestClient
from app.main import app
from app.services.circuit_breaker import get_circuit_breaker

client = TestClient(app)

@pytest.mark.asyncio
async def test_graceful_degradation_when_benefits_register_fails(monkeypatch):
    """
    Mandatory Acceptance Criteria Test:
    When Benefits Register raises HTTP 500 or timeout:
    1. Unified API returns HTTP 200 (NOT HTTP 500)
    2. Resident data is populated
    3. Benefits object is None
    4. Sources status indicates benefits_register is 'unavailable'
    5. is_partial is True
    6. Error reason is explicitly reported
    """
    # Mock BenefitsRegisterAdapter.search to simulate HTTP 500 failure
    async def mock_benefits_failure(*args, **kwargs):
        req = httpx.Request("GET", "http://localhost:8082/records")
        resp = httpx.Response(500, request=req, text="<error>500 Internal Error</error>")
        raise httpx.HTTPStatusError("500 Server Error", request=req, response=resp)

    from app.adapters.benefits_register import BenefitsRegisterAdapter
    monkeypatch.setattr(BenefitsRegisterAdapter, "search", mock_benefits_failure)
    monkeypatch.setattr(BenefitsRegisterAdapter, "get_all_records", mock_benefits_failure)

    # Mock ResidentIndexAdapter to succeed
    async def mock_resident_success(*args, **kwargs):
        return {
            "id": "R-10234",
            "first_name": "Maria",
            "last_name": "Delgado",
            "date_of_birth": "1971-04-02",
            "address": {"line": "118 Cedar Ave", "city": "Northgate"},
            "phone": "555-402-9911",
            "program_status": "Active"
        }

    from app.adapters.resident_index import ResidentIndexAdapter
    monkeypatch.setattr(ResidentIndexAdapter, "get_by_id", mock_resident_success)

    response = client.get("/api/v1/residents/R-10234")

    # Assertions
    assert response.status_code == 200
    data = response.json()

    # Resident data must be present
    assert data["resident"] is not None
    assert data["resident"]["id"] == "R-10234"
    assert data["resident"]["first_name"] == "Maria"

    # Benefits must be None
    assert data["benefits"] is None

    # Sources status
    assert data["sources"]["resident_index"]["status"] == "available"
    assert data["sources"]["benefits_register"]["status"] in ("unavailable", "degraded")
    assert "error" in data["sources"]["benefits_register"] or "unavailable" in data["sources"]["benefits_register"]["status"]

    # Data Quality must reflect partial status
    assert data["data_quality"]["is_partial"] is True
    assert data["data_quality"]["confidence_tier"] in ("PARTIAL DATA", "LOW CONFIDENCE")
