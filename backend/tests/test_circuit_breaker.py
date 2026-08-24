import pytest
import time
from app.services.circuit_breaker import CircuitBreaker, CircuitState

def test_circuit_breaker_transitions():
    cb = CircuitBreaker("test_service", failure_threshold=3, reset_seconds=0.2)
    assert cb.state == CircuitState.CLOSED
    assert cb.allow_request() is True

    # 1. Trigger failures up to threshold
    cb.record_failure()
    assert cb.state == CircuitState.CLOSED
    cb.record_failure()
    assert cb.state == CircuitState.CLOSED
    cb.record_failure()
    assert cb.state == CircuitState.OPEN

    # 2. Open state blocks requests
    assert cb.allow_request() is False

    # 3. Wait for reset timeout -> HALF_OPEN
    time.sleep(0.25)
    assert cb.allow_request() is True
    assert cb.state == CircuitState.HALF_OPEN

    # 4. Success in HALF_OPEN resets to CLOSED
    cb.record_success()
    assert cb.state == CircuitState.CLOSED
    assert cb.failure_count == 0
