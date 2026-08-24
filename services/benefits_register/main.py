import asyncio
import json
import os
import random
import xml.etree.ElementTree as ET
from typing import Optional
from fastapi import FastAPI, Response, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Benefits Register Legacy XML Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = os.path.join(os.path.dirname(__file__), "_xml_data.json")

def load_records():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

# Global chaos state for mock service (Day 2 Challenge: 40% failure rate)
CHAOS_MODE = {
    "simulate_failure": False,
    "simulate_slow": True,
    "delay_seconds": 1.5,
    "failure_rate": 0.40  # Permanently unreliable 40% failure rate for Day 2
}

def record_to_xml(record: dict) -> str:
    root = ET.Element("record")
    for key, val in record.items():
        child = ET.SubElement(root, key)
        child.text = str(val)
    return ET.tostring(root, encoding="utf-8").decode("utf-8")

def records_to_xml_list(records: list) -> str:
    root = ET.Element("records")
    for rec in records:
        rec_el = ET.SubElement(root, "record")
        for key, val in rec.items():
            child = ET.SubElement(rec_el, key)
            child.text = str(val)
    return ET.tostring(root, encoding="utf-8").decode("utf-8")

@app.get("/health", response_class=Response)
async def health_check():
    if CHAOS_MODE["simulate_failure"]:
        xml_err = "<health><status>DOWN</status><error>Internal System Error 500</error></health>"
        return Response(content=xml_err, status_code=500, media_type="application/xml")
    xml_resp = "<health><status>UP</status><service>Benefits Register</service></health>"
    return Response(content=xml_resp, media_type="application/xml")

@app.get("/records", response_class=Response)
async def get_records(
    q: Optional[str] = None,
    delay: Optional[float] = None,
    fail: Optional[bool] = None
):
    # Simulate intermittent 500 or chaos failure (40% default)
    should_fail = fail if fail is not None else (
        CHAOS_MODE["simulate_failure"] or (
            CHAOS_MODE["failure_rate"] > 0 and random.random() < CHAOS_MODE["failure_rate"]
        )
    )
    if should_fail:
        xml_err = "<error><code>500</code><message>Benefits Register System Failure</message></error>"
        return Response(content=xml_err, status_code=500, media_type="application/xml")

    # Simulate latency (~1.5s)
    sleep_time = delay if delay is not None else (CHAOS_MODE["delay_seconds"] if CHAOS_MODE["simulate_slow"] else 0.0)
    if sleep_time > 0:
        await asyncio.sleep(sleep_time)

    records = load_records()
    if q:
        q_clean = q.lower().strip()
        records = [
            r for r in records
            if q_clean in r["full_name"].lower()
            or q_clean in r["reference"].lower()
            or q_clean in r["benefit_code"].lower()
        ]

    xml_content = records_to_xml_list(records)
    return Response(content=xml_content, media_type="application/xml")

@app.get("/records/{ref:path}", response_class=Response)
async def get_record_by_ref(
    ref: str,
    delay: Optional[float] = None,
    fail: Optional[bool] = None
):
    should_fail = fail if fail is not None else (
        CHAOS_MODE["simulate_failure"] or (
            CHAOS_MODE["failure_rate"] > 0 and random.random() < CHAOS_MODE["failure_rate"]
        )
    )
    if should_fail:
        xml_err = "<error><code>500</code><message>Benefits Register System Failure</message></error>"
        return Response(content=xml_err, status_code=500, media_type="application/xml")

    sleep_time = delay if delay is not None else (CHAOS_MODE["delay_seconds"] if CHAOS_MODE["simulate_slow"] else 0.0)
    if sleep_time > 0:
        await asyncio.sleep(sleep_time)

    records = load_records()
    ref_clean = ref.lower().strip()
    for r in records:
        if r["reference"].lower() == ref_clean:
            return Response(content=record_to_xml(r), media_type="application/xml")

    xml_404 = f"<error><code>404</code><message>Record {ref} not found</message></error>"
    return Response(content=xml_404, status_code=404, media_type="application/xml")

@app.post("/admin/chaos")
async def set_chaos(
    simulate_failure: Optional[bool] = None,
    simulate_slow: Optional[bool] = None,
    delay_seconds: Optional[float] = None,
    failure_rate: Optional[float] = None
):
    if simulate_failure is not None:
        CHAOS_MODE["simulate_failure"] = simulate_failure
    if simulate_slow is not None:
        CHAOS_MODE["simulate_slow"] = simulate_slow
    if delay_seconds is not None:
        CHAOS_MODE["delay_seconds"] = delay_seconds
    if failure_rate is not None:
        CHAOS_MODE["failure_rate"] = failure_rate
    return {"status": "ok", "chaos": CHAOS_MODE}

if __name__ == "__main__":
    import argparse
    import uvicorn

    parser = argparse.ArgumentParser(description="Benefits Register XML Service")
    parser.add_argument("--port", type=int, default=8082, help="Port to run server on")
    parser.add_argument("--failure-rate", type=float, default=0.40, help="Intermittent failure rate (0.0 to 1.0)")
    args = parser.parse_args()

    CHAOS_MODE["failure_rate"] = args.failure_rate
    print(f"Starting Benefits Register XML Service on port {args.port} with failure_rate={args.failure_rate}")
    uvicorn.run("main:app", host="0.0.0.0", port=args.port, reload=False)

