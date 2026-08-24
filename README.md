# No Wrong Door · Autonomous Resilient Resident Integration Platform

> **"One resident. One view. Even when systems fail."**

![Brite Spark 2026](https://img.shields.io/badge/Brite_Spark-Day_2_Surprise_Challenge-0284c7?style=for-the-badge)
![40% Failure Rate](https://img.shields.io/badge/Benefits_Register-40%25_Failure_Rate-f59e0b?style=for-the-badge)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6?style=for-the-badge&logo=typescript)

**No Wrong Door** is an autonomous, self-healing resident integration platform built for Brite Spark 2026. On Day 2, the **Benefits Register** XML service is permanently set to a **40% failure rate** (`python3 services/xml_service.py --port 8082 --failure-rate 0.40`). The platform manages this condition autonomously using bounded retries, singleflight request coalescing, circuit breaking, smart caching, and background recovery.

---

## 🏛 System Architecture

```text
                  Unified Client / Dashboard
                             │
                             ▼
                  Unified Integration API
                  (FastAPI - Port 8000)
                             │
            ┌────────────────┴────────────────┐
            ▼                                 ▼
   Resident Index Adapter           Benefits Register Adapter
    (REST / JSON Client)               (Legacy XML Client)
            │                                 │
            ▼                                 ▼
   Resident Index Mock              Benefits Register Mock (40% Fail)
     (REST - Port 8081)               (XML - Port 8082 --failure-rate 0.40)
```

---

## 🌟 Core Resilience Capabilities

1. **Request Coalescing (Singleflight Pattern)**: Prevents multiple concurrent requests for the same resident from creating redundant upstream traffic to the 40% failing Benefits Register. Identical concurrent requests share a single upstream HTTP call.
2. **Bounded Retries with Exponential Backoff & Jitter**: Centralized policy limiting retries to 3 max attempts with randomized jitter and strict timeouts.
3. **Independent Circuit Breakers**: Per-source state machines (`CLOSED`, `OPEN`, `HALF-OPEN`). When Benefits Register fails repeatedly, the circuit trips to `OPEN` to protect the service and serve stale cache instantly without hanging callers.
4. **Smart TTL Cache & Automatic Background Refresh**: Serves cached data marked as `FRESH` (0-5m) or `STALE` (5-30m). When serving stale cache or when a source recovers, the backend automatically triggers background revalidation.
5. **Graceful Degradation**: On Benefits Register outage, the API returns **HTTP 200** with resident details populated and `benefits: null`. The UI displays **PARTIAL DATA / BENEFITS REGISTER TEMPORARILY UNAVAILABLE** instead of falsely claiming "No benefits found".
6. **Safe Identity Resolution**: When Benefits Register is offline, `identity_match` returns `status: "unavailable"` with reason `benefits_source_unavailable` to prevent false identity claims.
7. **Duplicate-Proof REST Pagination**: Automatically deduplicates Resident Index records across paginated endpoints using canonical IDs (`R-10234`).
8. **Explainable Data Lineage**: Field-level attribution exposing exact source system, retrieval timestamp, freshness status, and confidence score ("Why do we know this?").
9. **Incident Request Timeline**: Automatic request execution tracer recording every step, latency, retry, singleflight coalesced status, and circuit state transition.
10. **Resilience Lab**: Control panel displaying observed 40% failure rates, coalesced request counts, total retries, and live circuit breaker states.

---

## 🚀 Quick Start (One-Command Launch)

### Option A: PowerShell Script (Windows)
```powershell
.\run.ps1
```

### Option B: Bash Script (Linux/macOS)
```bash
chmod +x run.sh
./run.sh
```

### Option C: Docker Compose (Clean Clone)
```bash
docker compose up --build
```

---

## 🔗 Endpoint Summary

| Service | Port | Endpoint / Purpose |
| :--- | :--- | :--- |
| **Unified API** | `8000` | `GET /api/v1/residents/{id}` - Complete unified view |
| **Unified API** | `8000` | `GET /api/v1/residents/search?q=maria` - Unified search |
| **Unified Health** | `8000` | `GET /api/v1/system/health` - Observability telemetry |
| **Resilience Admin**| `8000` | `POST /api/v1/admin/chaos` - Chaos control proxy |
| **Resident Index** | `8081` | `GET /residents?page=1&page_size=25` - REST Mock |
| **Benefits Register**| `8082` | `GET /records` - Legacy XML Mock |
| **Operations Dashboard**| `5173` | `http://localhost:5173` - Modern React Dashboard |

---

## 🧪 Running Automated Tests

```bash
cd backend
py -m pytest -v
```

Tests cover:
- REST and XML parsing
- Deduplication across REST pages
- Identity resolution confidence scoring & normalization
- Exponential backoff retry execution
- Circuit breaker state transitions (`CLOSED` -> `OPEN` -> `HALF-OPEN` -> `CLOSED`)
- Smart TTL cache hits and stale cache fallback
- Graceful degradation when Benefits Register returns HTTP 500/timeout (asserting HTTP 200 with partial status and no false "no benefits" claim)

---

## 📽 Judge Presentation Guide (Demo Steps)

1. **Normal Flow**: Search `Maria Delgado`. Show high confidence (97%), fast REST response, XML response, field lineage, clean system status.
2. **Benefits Failure**: Click **Resilience Lab**, enable **Simulate 500 Failure** on Benefits Register. Search again. Observe:
   - Backend retries automatically
   - API returns HTTP 200 with partial resident data
   - UI clearly states **BENEFITS REGISTER TEMPORARILY UNAVAILABLE** (never claiming "no benefits found")
3. **Circuit Breaker**: Trigger 3 consecutive failures. Circuit transitions to `OPEN`. API fails fast without waiting for timeouts.
4. **Stale Cache Fallback**: Disable failure, verify cached data serves with `stale: true` notice.
5. **Data Lineage & Trace**: Click **Why do we know this?** and **View Request Incident Trace** to inspect step-by-step backend timing and provenance.
