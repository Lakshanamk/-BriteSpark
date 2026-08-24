import os
from pydantic import BaseModel

class Settings(BaseModel):
    RESIDENT_INDEX_URL: str = os.getenv("RESIDENT_INDEX_URL", "http://localhost:8081")
    BENEFITS_REGISTER_URL: str = os.getenv("BENEFITS_REGISTER_URL", "http://localhost:8082")
    
    CACHE_TTL_SECONDS: int = int(os.getenv("CACHE_TTL_SECONDS", "300"))
    CACHE_STALE_TTL_SECONDS: int = int(os.getenv("CACHE_STALE_TTL_SECONDS", "1800"))
    
    RETRY_MAX_ATTEMPTS: int = int(os.getenv("RETRY_MAX_ATTEMPTS", "3"))
    RETRY_BACKOFF_FACTOR: float = float(os.getenv("RETRY_BACKOFF_FACTOR", "0.2"))
    
    REQUEST_TIMEOUT_SECONDS: float = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "3.0"))
    
    CIRCUIT_FAILURE_THRESHOLD: int = int(os.getenv("CIRCUIT_FAILURE_THRESHOLD", "3"))
    CIRCUIT_RESET_SECONDS: float = float(os.getenv("CIRCUIT_RESET_SECONDS", "15.0"))

settings = Settings()
