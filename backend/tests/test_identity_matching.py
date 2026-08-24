import pytest
from app.services.identity_matching import (
    IdentityMatcher,
    normalize_name,
    normalize_address,
    calculate_name_similarity
)

def test_normalize_name():
    assert normalize_name("DELGADO, Maria") == "maria delgado"
    assert normalize_name("  Maria   Delgado ") == "maria delgado"

def test_normalize_address():
    assert normalize_address("118 Cedar Ave") == "118 cedar avenue"
    assert normalize_address("42 Pine St") == "42 pine street"

def test_identity_matching_exact_match():
    resident = {
        "first_name": "Maria",
        "last_name": "Delgado",
        "date_of_birth": "1971-04-02",
        "address": {"line": "118 Cedar Ave", "city": "Northgate"}
    }
    benefit = {
        "full_name": "DELGADO, Maria",
        "date_of_birth": "1971-04-02",
        "address": "118 Cedar Avenue, Northgate"
    }

    status, confidence, method, reasons = IdentityMatcher.match_resident_and_benefit(resident, benefit)
    assert status == "matched"
    assert confidence >= 0.90
    assert "DOB matches exactly" in reasons

def test_identity_matching_possible_match():
    resident = {
        "first_name": "Maria",
        "last_name": "Delgado",
        "date_of_birth": "1971-04-02",
        "address": {"line": "99 Oak St", "city": "Springfield"} # Different address
    }
    benefit = {
        "full_name": "DELGADO, Maria",
        "date_of_birth": "1971-04-02",
        "address": "118 Cedar Avenue, Northgate"
    }

    status, confidence, method, reasons = IdentityMatcher.match_resident_and_benefit(resident, benefit)
    assert status in ("matched", "possible_match")
    assert 0.70 <= confidence < 0.95

def test_identity_matching_no_match():
    resident = {
        "first_name": "John",
        "last_name": "Doe",
        "date_of_birth": "1995-01-01",
        "address": {"line": "1 Main St", "city": "Springfield"}
    }
    benefit = {
        "full_name": "DELGADO, Maria",
        "date_of_birth": "1971-04-02",
        "address": "118 Cedar Avenue, Northgate"
    }

    status, confidence, method, reasons = IdentityMatcher.match_resident_and_benefit(resident, benefit)
    assert status == "unmatched"
    assert confidence < 0.70
