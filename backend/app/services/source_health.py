import time
from typing import Dict, Any
from app.services.circuit_breaker import get_circuit_breaker
from app.services.cache_manager import cache_manager
from app.services.request_coalescer import request_coalescer

class SourceHealthTracker:
    def __init__(self):
        self._stats: Dict[str, Dict[str, Any]] = {
            "resident_index": {
                "total_requests": 0,
                "successful_requests": 0,
                "failed_requests": 0,
                "retries_count": 0,
                "timeouts_count": 0,
                "total_latency_ms": 0.0,
                "last_latency_ms": 0.0,
                "last_success_time": None,
                "last_failure_time": None
            },
            "benefits_register": {
                "total_requests": 0,
                "successful_requests": 0,
                "failed_requests": 0,
                "retries_count": 0,
                "timeouts_count": 0,
                "total_latency_ms": 0.0,
                "last_latency_ms": 0.0,
                "last_success_time": None,
                "last_failure_time": None
            }
        }

    def record_request(
        self,
        source: str,
        success: bool,
        latency_ms: float,
        retries: int = 0,
        is_timeout: bool = False
    ):
        if source not in self._stats:
            return
        st = self._stats[source]
        st["total_requests"] += 1
        st["total_latency_ms"] += latency_ms
        st["last_latency_ms"] = round(latency_ms, 2)
        st["retries_count"] += retries
        if is_timeout:
            st["timeouts_count"] += 1

        if success:
            st["successful_requests"] += 1
            st["last_success_time"] = time.time()
        else:
            st["failed_requests"] += 1
            st["last_failure_time"] = time.time()

    def get_health_report(self) -> Dict[str, Any]:
        report = {}
        overall = "healthy"

        for source in ["resident_index", "benefits_register"]:
            st = self._stats[source]
            cb = get_circuit_breaker(source)

            total = st["total_requests"]
            success_rate = (st["successful_requests"] / total * 100.0) if total > 0 else 100.0
            failure_rate = (st["failed_requests"] / total * 100.0) if total > 0 else 0.0
            avg_latency = (st["total_latency_ms"] / total) if total > 0 else st["last_latency_ms"]

            if cb.state.value == "OPEN" or failure_rate >= 25.0:
                source_status = "degraded"
                overall = "degraded"
            elif cb.state.value == "HALF_OPEN":
                source_status = "testing"
                if overall != "degraded":
                    overall = "degraded"
            else:
                source_status = "healthy"

            report[source] = {
                "status": source_status,
                "latency_ms": round(avg_latency, 2),
                "success_rate": round(success_rate, 1),
                "observed_failure_rate": round(failure_rate, 1),
                "total_requests": total,
                "failed_requests": st["failed_requests"],
                "retries_count": st["retries_count"],
                "timeouts_count": st["timeouts_count"],
                "circuit_state": cb.state.value,
                "failure_count": cb.failure_count,
                "last_success": st["last_success_time"],
                "last_failure": st["last_failure_time"]
            }

        return {
            "overall": overall,
            "timestamp": time.time(),
            "sources": report,
            "cache": cache_manager.get_stats(),
            "singleflight": {
                "coalesced_requests_count": request_coalescer.coalesced_count
            }
        }

source_health_tracker = SourceHealthTracker()

