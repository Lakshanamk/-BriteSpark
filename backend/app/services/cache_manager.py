import asyncio
import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional, Tuple, Callable, Awaitable
from app.config import settings

class CacheEntry:
    def __init__(self, key: str, data: Any, timestamp: float = None):
        self.key = key
        self.data = data
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.formatted_time = datetime.fromtimestamp(self.timestamp, tz=timezone.utc).strftime("%H:%M:%S UTC")

    def age() -> float:
        return time.time() - self.timestamp

    def is_fresh(self, fresh_ttl: int = settings.CACHE_TTL_SECONDS) -> bool:
        return (time.time() - self.timestamp) <= fresh_ttl

    def is_usable_stale(
        self,
        fresh_ttl: int = settings.CACHE_TTL_SECONDS,
        stale_ttl: int = settings.CACHE_STALE_TTL_SECONDS
    ) -> bool:
        age_sec = time.time() - self.timestamp
        return fresh_ttl < age_sec <= stale_ttl

    def is_expired(self, stale_ttl: int = settings.CACHE_STALE_TTL_SECONDS) -> bool:
        return (time.time() - self.timestamp) > stale_ttl

class CacheManager:
    """
    In-memory smart TTL cache manager supporting fresh/stale classification,
    background revalidation, and cache statistics.
    """

    def __init__(self):
        self._store: Dict[str, CacheEntry] = {}
        self._background_tasks = set()
        self.fallback_count: int = 0

    def get(self, key: str) -> Tuple[Optional[Any], str, float, Optional[str]]:
        """
        Returns (data, status, age_seconds, formatted_timestamp)
        status: "FRESH", "STALE", "EXPIRED", "MISS"
        """
        entry = self._store.get(key)
        if not entry:
            return None, "MISS", 0.0, None

        age_sec = round(time.time() - entry.timestamp, 1)

        if entry.is_fresh():
            return entry.data, "FRESH", age_sec, entry.formatted_time
        elif entry.is_usable_stale():
            self.fallback_count += 1
            return entry.data, "STALE", age_sec, entry.formatted_time
        else:
            return entry.data, "EXPIRED", age_sec, entry.formatted_time

    def set(self, key: str, data: Any):
        self._store[key] = CacheEntry(key, data)

    def trigger_background_refresh(self, key: str, coro_fn: Callable[[], Awaitable[Any]]):
        """
        Launches async background task to refresh stale cache without blocking response.
        """
        async def _run_refresh():
            try:
                await coro_fn()
            except Exception as e:
                pass  # Silent background refresh failure handling

        try:
            loop = asyncio.get_running_loop()
            task = loop.create_task(_run_refresh())
            self._background_tasks.add(task)
            task.add_done_callback(self._background_tasks.discard)
        except RuntimeError:
            pass  # No running event loop

    def clear(self):
        self._store.clear()
        self.fallback_count = 0

    def get_stats(self) -> Dict[str, Any]:
        fresh_count = 0
        stale_count = 0
        expired_count = 0
        for entry in self._store.values():
            if entry.is_fresh():
                fresh_count += 1
            elif entry.is_usable_stale():
                stale_count += 1
            else:
                expired_count += 1
        return {
            "total_entries": len(self._store),
            "fresh": fresh_count,
            "stale": stale_count,
            "expired": expired_count,
            "stale_fallbacks_served": self.fallback_count
        }

cache_manager = CacheManager()

