import json
import os
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Resident Index Mock Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = os.path.join(os.path.dirname(__file__), "_rest_data.json")

def load_residents():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

# Global chaos state for mock testing
CHAOS_MODE = {
    "simulate_failure": False,
    "simulate_duplicates": False
}

@app.get("/health")
def health_check():
    if CHAOS_MODE["simulate_failure"]:
        raise HTTPException(status_code=500, detail="Resident Index Simulated Failure")
    return {"status": "UP", "service": "Resident Index"}

@app.get("/residents")
def get_residents(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    q: Optional[str] = None,
    duplicate_simulation: Optional[bool] = None
):
    if CHAOS_MODE["simulate_failure"]:
        raise HTTPException(status_code=500, detail="Resident Index Service Unavailable")
        
    residents = load_residents()

    if q:
        q_clean = q.lower().strip()
        residents = [
            r for r in residents
            if q_clean in r["first_name"].lower()
            or q_clean in r["last_name"].lower()
            or q_clean in f"{r['first_name']} {r['last_name']}".lower()
            or q_clean in r["id"].lower()
        ]

    # Inject deliberate duplicate across pages if chaos flag or query param set
    should_duplicate = duplicate_simulation if duplicate_simulation is not None else CHAOS_MODE["simulate_duplicates"]
    if should_duplicate and len(residents) > 0:
        # Clone first resident and insert into later index to simulate REST pagination duplicates
        dup_resident = residents[0].copy()
        residents_with_dups = list(residents)
        insert_idx = min(3, len(residents_with_dups))
        residents_with_dups.insert(insert_idx, dup_resident)
        residents = residents_with_dups

    total_count = len(residents)
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    page_items = residents[start_idx:end_idx]

    return {
        "page": page,
        "page_size": page_size,
        "total_count": total_count,
        "total_pages": (total_count + page_size - 1) // page_size if page_size else 1,
        "data": page_items
    }

@app.get("/residents/{resident_id}")
def get_resident_by_id(resident_id: str):
    if CHAOS_MODE["simulate_failure"]:
        raise HTTPException(status_code=500, detail="Resident Index Service Unavailable")
        
    residents = load_residents()
    for r in residents:
        if r["id"].lower() == resident_id.lower():
            return r
    raise HTTPException(status_code=404, detail="Resident not found")

@app.post("/admin/chaos")
def set_chaos(simulate_failure: Optional[bool] = None, simulate_duplicates: Optional[bool] = None):
    if simulate_failure is not None:
        CHAOS_MODE["simulate_failure"] = simulate_failure
    if simulate_duplicates is not None:
        CHAOS_MODE["simulate_duplicates"] = simulate_duplicates
    return {"status": "ok", "chaos": CHAOS_MODE}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8081, reload=True)
