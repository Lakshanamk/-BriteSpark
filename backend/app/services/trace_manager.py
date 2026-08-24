from datetime import datetime, timezone
import time
from typing import List, Dict, Any

class RequestTracer:
    def __init__(self):
        self.steps: List[Dict[str, Any]] = []
        self._start_time = time.time()

    def add_step(self, step: str, detail: str, duration_ms: float = None):
        now_str = datetime.now(timezone.utc).strftime("%H:%M:%S.%f")[:-3]
        if duration_ms is None:
            duration_ms = round((time.time() - self._start_time) * 1000, 2)
        self.steps.append({
            "timestamp": now_str,
            "step": step,
            "detail": detail,
            "duration_ms": duration_ms
        })

    def get_trace(self) -> List[Dict[str, Any]]:
        return self.steps
