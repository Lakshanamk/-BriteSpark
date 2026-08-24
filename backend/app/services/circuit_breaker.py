import time
from enum import Enum
from typing import Dict, Any, Optional
from app.config import settings

class CircuitState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

class CircuitBreaker:
    """
    Production-style Circuit Breaker for independent external sources.
    """

    def __init__(
        self,
        name: str,
        failure_threshold: int = settings.CIRCUIT_FAILURE_THRESHOLD,
        reset_seconds: float = settings.CIRCUIT_RESET_SECONDS
    ):
        self.name = name
        self.failure_threshold = failure_threshold
        self.reset_seconds = reset_seconds
        
        self.state: CircuitState = CircuitState.CLOSED
        self.failure_count: int = 0
        self.success_count: int = 0
        self.last_state_change: float = time.time()
        self.last_failure_time: Optional[float] = None

    def allow_request(self) -> bool:
        now = time.time()
        if self.state == CircuitState.CLOSED:
            return True

        if self.state == CircuitState.OPEN:
            if now - self.last_state_change >= self.reset_seconds:
                self.state = CircuitState.HALF_OPEN
                self.last_state_change = now
                return True
            return False

        if self.state == CircuitState.HALF_OPEN:
            return True

        return False

    def record_success(self):
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.CLOSED
            self.failure_count = 0
            self.last_state_change = time.time()
        elif self.state == CircuitState.CLOSED:
            self.failure_count = 0
        self.success_count += 1

    def record_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.state == CircuitState.CLOSED and self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
            self.last_state_change = time.time()
        elif self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.OPEN
            self.last_state_change = time.time()

    def get_status(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "state": self.state.value,
            "failure_count": self.failure_count,
            "success_count": self.success_count,
            "last_state_change": self.last_state_change,
            "reset_seconds": self.reset_seconds
        }

# Global registry of circuit breakers per source
circuit_breakers: Dict[str, CircuitBreaker] = {
    "resident_index": CircuitBreaker("resident_index"),
    "benefits_register": CircuitBreaker("benefits_register")
}

def get_circuit_breaker(source_name: str) -> CircuitBreaker:
    if source_name not in circuit_breakers:
        circuit_breakers[source_name] = CircuitBreaker(source_name)
    return circuit_breakers[source_name]
