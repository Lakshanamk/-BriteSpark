# Architectural Decisions & Explicit Degradation Policy

This document details key architectural decisions, design tradeoffs, and the explicit system degradation matrix for **No Wrong Door**.

---

## 1. Architectural Philosophy & Day-Two Change Resilience

### Decision: Independent Source Adapters via Protocol Interface
To prevent tight coupling between core orchestration logic and external vendor data formats, all source interactions are encapsulated within independent adapter implementations (`ResidentIndexAdapter` and `BenefitsRegisterAdapter`) adhering to a strict `SourceAdapter` protocol interface.

**Day-Two Resilience Benefit**: If a future source system (e.g. GraphQL, Postgres, SOAP) is added on Day Two, a new adapter class can be added without modifying the core aggregation service, circuit breakers, cache managers, or API controllers.

---

## 2. Explicit System Degradation Policy Matrix

| Situation | System Behavior | HTTP Status Code | Caller Payload Details | Retry Behavior | Cache Usage | Circuit Breaker Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Both Sources Healthy** | Full unified response returned | `HTTP 200` | `resident` + `benefits` + `identity_match` + `lineage` + `trace` | Normal execution | Updated with fresh data | `CLOSED` |
| **Benefits Register 500 Error** | Graceful partial degradation | `HTTP 200` | `resident` populated, `benefits: null`, `is_partial: true`, `sources.benefits_register.status: unavailable` | 3 attempts with exponential backoff & jitter | Serves stale cache if available; else null | Records failure; opens circuit if failure threshold reached |
| **Benefits Register Timeout** | Graceful partial degradation | `HTTP 200` | `resident` populated, `benefits: null`, `is_partial: true`, `error: timeout_after_retries` | Retries until timeout window expires | Serves stale cache if available | Records failure; opens circuit if consecutive timeouts occur |
| **Circuit Breaker OPEN** | Fast-fail protection | `HTTP 200` | Fails fast without waiting 1.5s delay. Returns stale cache or partial resident data | Bypasses external HTTP request | Serves stale cache if present | Remains `OPEN` for 15s reset window before testing `HALF-OPEN` |
| **Resident Index Fails, Benefits Online** | Partial benefits view | `HTTP 200` | `resident: null`, `benefits` populated, `is_partial: true`, `sources.resident_index.status: unavailable` | 3 attempts with backoff | Serves stale cache if present | Resident Index circuit records failure independently |
| **Both Sources Offline** | Service degradation fallback | `HTTP 200` | Returns stale cache if available, or empty structure with `sources` reporting both unavailable | Max retries attempted | Serves stale cache marked `stale: true` | Both circuits `OPEN` |
| **Duplicate REST Pages** | Automatic deduplication | `HTTP 200` | Deduplicates records by canonical Resident ID `R-...` before identity matching | N/A | Cached deduplicated list | Normal operation |
| **Uncertain Identity Match** | Safe non-merging | `HTTP 200` | Returns `status: possible_match` or `unmatched`. `benefits: null` if confidence < 0.70 | N/A | N/A | Normal operation |

---

## 3. Key Design Tradeoffs

1. **In-Memory Circuit Breaker & Smart TTL Cache vs Redis**:
   - *Choice*: Used thread-safe in-memory Python structures for zero-external-dependency portability during hackathon evaluation while preserving exact production state transition semantics (`CLOSED` -> `OPEN` -> `HALF-OPEN` -> `CLOSED`).
2. **Probabilistic Weighted Identity Resolution vs Hard Key Matching**:
   - *Choice*: Used weighted string/address normalization & token similarity matching because legacy source systems lacked unified foreign key pointers (`R-10234` vs `NO/2019/4234`).

---

## 4. Day 2 Surprise Challenge: Permanent 40% Benefits Register Failure

### What Changed?
The Benefits Register XML microservice is configured with `--failure-rate 0.40`, causing 40% of HTTP requests to fail randomly with HTTP 500 or timeout errors.

### Why Retry Alone Was Insufficient
Retrying an unreliable 40% failing source without constraints creates **retry storms** and multiplies backend latency. If 5 concurrent users query the same resident while the source fails 40% of the time, 15 redundant HTTP calls would hammer the downstream service.

### Solution Architecture Introduced on Day 2:
1. **Singleflight Request Coalescing (`request_coalescer.py`)**:
   - Concurrent incoming requests for the same resident coalesce into **ONE** in-flight upstream HTTP call. The shared result is distributed to all callers.
2. **Bounded Retries with Exponential Backoff & Jitter**:
   - Strictly capped at 3 attempts with random jitter and 3.0s per-attempt timeout.
3. **Stale-While-Degraded with Automatic Background Refresh**:
   - On upstream failure, stale cache data is returned immediately (`stale: true`). An asynchronous background task revalidates the cache when the source recovers.
4. **Safe Identity Resolution Exit**:
   - When Benefits Register is offline and no cache exists, `identity_match` returns `status: "unavailable"` with reason `benefits_source_unavailable` to prevent false identity claims.
