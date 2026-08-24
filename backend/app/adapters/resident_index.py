import time
from typing import List, Optional, Dict, Any
import httpx
from app.config import settings

class ResidentIndexAdapter:
    source_name = "resident_index"

    def __init__(self, base_url: str = settings.RESIDENT_INDEX_URL):
        self.base_url = base_url.rstrip("/")

    async def get_by_id(self, resident_id: str, client: Optional[httpx.AsyncClient] = None) -> Optional[Dict[str, Any]]:
        should_close = False
        if client is None:
            client = httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS)
            should_close = True
        try:
            url = f"{self.base_url}/residents/{resident_id}"
            resp = await client.get(url)
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
            return resp.json()
        finally:
            if should_close:
                await client.aclose()

    async def search(self, query: str, client: Optional[httpx.AsyncClient] = None) -> List[Dict[str, Any]]:
        should_close = False
        if client is None:
            client = httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS)
            should_close = True
        try:
            url = f"{self.base_url}/residents?q={query}"
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()
            return data.get("data", [])
        finally:
            if should_close:
                await client.aclose()

    async def fetch_all_pages(self, page_size: int = 25, client: Optional[httpx.AsyncClient] = None) -> List[Dict[str, Any]]:
        should_close = False
        if client is None:
            client = httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS)
            should_close = True
        try:
            all_records = []
            page = 1
            while True:
                url = f"{self.base_url}/residents?page={page}&page_size={page_size}"
                resp = await client.get(url)
                resp.raise_for_status()
                payload = resp.json()
                items = payload.get("data", [])
                if not items:
                    break
                all_records.extend(items)
                total_pages = payload.get("total_pages", 1)
                if page >= total_pages:
                    break
                page += 1
            return all_records
        finally:
            if should_close:
                await client.aclose()

    async def check_health(self, client: Optional[httpx.AsyncClient] = None) -> Dict[str, Any]:
        should_close = False
        if client is None:
            client = httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS)
            should_close = True
        start = time.time()
        try:
            url = f"{self.base_url}/health"
            resp = await client.get(url)
            latency = (time.time() - start) * 1000
            if resp.status_code == 200:
                return {"status": "healthy", "latency_ms": round(latency, 2)}
            return {"status": "unhealthy", "latency_ms": round(latency, 2), "error": f"HTTP {resp.status_code}"}
        except Exception as e:
            latency = (time.time() - start) * 1000
            return {"status": "unhealthy", "latency_ms": round(latency, 2), "error": str(e)}
        finally:
            if should_close:
                await client.aclose()
