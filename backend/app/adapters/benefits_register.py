import time
import xml.etree.ElementTree as ET
from typing import List, Optional, Dict, Any
import httpx
from app.config import settings

def parse_record_element(elem: ET.Element) -> Dict[str, Any]:
    record = {}
    for child in elem:
        record[child.tag] = child.text if child.text else ""
    return record

def parse_xml_records(xml_string: str) -> List[Dict[str, Any]]:
    records = []
    try:
        root = ET.fromstring(xml_string)
        if root.tag == "record":
            records.append(parse_record_element(root))
        elif root.tag == "records":
            for child in root.findall("record"):
                records.append(parse_record_element(child))
    except Exception as e:
        print(f"XML Parsing error: {e}")
    return records

class BenefitsRegisterAdapter:
    source_name = "benefits_register"

    def __init__(self, base_url: str = settings.BENEFITS_REGISTER_URL):
        self.base_url = base_url.rstrip("/")

    async def get_by_id(self, ref: str, client: Optional[httpx.AsyncClient] = None) -> Optional[Dict[str, Any]]:
        should_close = False
        if client is None:
            client = httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS)
            should_close = True
        try:
            url = f"{self.base_url}/records/{ref}"
            resp = await client.get(url)
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
            recs = parse_xml_records(resp.text)
            return recs[0] if recs else None
        finally:
            if should_close:
                await client.aclose()

    async def search(self, query: str, client: Optional[httpx.AsyncClient] = None) -> List[Dict[str, Any]]:
        should_close = False
        if client is None:
            client = httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS)
            should_close = True
        try:
            url = f"{self.base_url}/records?q={query}"
            resp = await client.get(url)
            resp.raise_for_status()
            return parse_xml_records(resp.text)
        finally:
            if should_close:
                await client.aclose()

    async def get_all_records(self, client: Optional[httpx.AsyncClient] = None) -> List[Dict[str, Any]]:
        should_close = False
        if client is None:
            client = httpx.AsyncClient(timeout=settings.REQUEST_TIMEOUT_SECONDS)
            should_close = True
        try:
            url = f"{self.base_url}/records"
            resp = await client.get(url)
            resp.raise_for_status()
            return parse_xml_records(resp.text)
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
