# 🏆 No Wrong Door: Autonomous Resilient Resident Integration Platform
> **Brite Spark 2026 Hackathon Presentation**  
> *"One resident. One view. Even when systems fail."*

---

## 📌 Executive Summary & Product Vision

```mermaid
graph TD
    A[Unreliable Legacy REST Index<br/>Port 8081 · Duplicate Records] -->|Raw REST/JSON| C[⚡ NO WRONG DOOR<br/>Unified Integration Platform]
    B[Unreliable Legacy Benefits Register<br/>Port 8082 · 40% Permanent Failures] -->|Raw XML| C
    C -->|Single Unified REST API| D[💻 Operations Dashboard<br/>High Confidence Resident View]
```

### The Problem
Government case workers must navigate multiple disconnected, legacy software systems with conflicting formats (JSON vs XML), slow responses (1.5s delay), duplicate paginated records, and frequent intermittent server crashes (**40% failure rate**).

### The Solution
**No Wrong Door** abstracts system complexity behind a single API (`GET /api/v1/residents/{id}`). It autonomously handles **fetching, deduplication, identity resolution, retries, singleflight request coalescing, circuit breaking, caching, graceful degradation, and automatic recovery**.

---

## 🏛 1. System Architecture

The platform uses a clean, decoupled **Layered Architecture** ensuring Day-2 change resilience:

```mermaid
graph TB
    subgraph Frontend Layer
        UI["💻 React 18 + TypeScript Dashboard<br/>Port 5173"]
        RL["🧪 Resilience Lab & Telemetry Drawer"]
    end

    subgraph Unified API & Orchestration Layer
        API["⚡ FastAPI Controller (/api/v1)<br/>Port 8000"]
        AGG["🔄 Aggregation & Orchestration Service"]
        IDM["🧠 Weighted Identity Resolution Engine"]
        DED["Deduplication Engine (Canonical R-ID)"]
        DQE["📊 Data Quality Scoring Engine"]
    end

    subgraph Resilience Pipeline
        SFL["🔀 Request Coalescer (Singleflight)"]
        CB["🔌 Independent Circuit Breakers"]
        RTY["🔁 Bounded Retry Manager (Max 3 Attempts)"]
        CACHE["💾 Smart TTL Cache (Fresh / Stale)"]
    end

    subgraph Independent Source Adapters
        RA["Resident Index REST Adapter"]
        BA["Benefits Register XML Adapter"]
    end

    subgraph Legacy Source Microservices
        RI["🏢 Resident Index REST Service<br/>Port 8081"]
        BR["📑 Benefits Register XML Service<br/>Port 8082 (40% Failure Rate)"]
    end

    UI --> API
    RL --> API
    API --> AGG
    AGG --> DED
    AGG --> IDM
    AGG --> DQE
    AGG --> SFL
    SFL --> CB
    CB --> RTY
    RTY --> CACHE
    RTY --> RA
    RTY --> BA
    RA --> RI
    BA --> BR
```

---

## 🛡 2. Multi-Layer Autonomous Resilience Pipeline

When an incoming request is processed, it passes through 6 automated defense layers before reaching the client:

```mermaid
flowchart TD
    Start([Client Unified Request]) --> CacheCheck{1. Smart Cache Hit?}
    CacheCheck -- Fresh Cache (0-5m) --> ReturnFresh[Return Fresh Cache Data immediately]
    CacheCheck -- Cache Miss / Expired --> Singleflight{2. Singleflight Coalescing?}
    
    Singleflight -- In-Flight Duplicate Request --> AwaitLeader[Await Leader Execution Future]
    AwaitLeader --> SharedResult[Return Shared Coalesced Result]
    
    Singleflight -- First Request Leader --> CircuitCheck{3. Circuit Breaker OPEN?}
    CircuitCheck -- Yes (OPEN) --> ServeStale1{Stale Cache Exists?}
    ServeStale1 -- Yes --> ReturnStale1[Return Stale Cache + Warning]
    ServeStale1 -- No --> ReturnPartial1[Return Partial Data + Circuit Open Reason]
    
    CircuitCheck -- No (CLOSED / HALF-OPEN) --> ExecRetry[4. Bounded Retry Engine<br/>Attempt 1..3 with Backoff & Jitter]
    
    ExecRetry -- Success --> UpdateCache[Update Smart Cache + Record Circuit Success]
    UpdateCache --> Match[5. Weighted Identity Resolution]
    Match --> Quality[6. Dynamic Data Quality Scoring]
    Quality --> Deliver[Deliver HTTP 200 Complete Unified View]
    
    ExecRetry -- Exhausted 3 Retries (40% Fail) --> ServeStale2{Stale Cache Exists?}
    ServeStale2 -- Yes --> BgTask[Launch Async Background Refresh] --> ReturnStale2[Return Stale Cache + Stale Warning]
    ServeStale2 -- No --> Degrade[Graceful Degradation] --> Partial2[Return HTTP 200 Partial Data<br/>resident != null, benefits == null]
```

---

## 🔀 3. Singleflight Request Coalescing Pipeline (Day 2 Innovation)

Under the **40% failure rate** challenge, multiple concurrent requests for the same resident would cause retry storms. Request coalescing intercepts duplicate in-flight queries:

```mermaid
sequenceDiagram
    autonumber
    actor Client A
    actor Client B
    actor Client C
    participant Coalescer as Request Coalescer (Singleflight)
    participant Benefits as Benefits Register XML (Port 8082)

    Client A->>Coalescer: GET /residents/R-10234
    Note over Coalescer: Leader Request registered in-flight
    Client B->>Coalescer: GET /residents/R-10234
    Note over Coalescer: Coalesced: Client B awaits Leader Future
    Client C->>Coalescer: GET /residents/R-10234
    Note over Coalescer: Coalesced: Client C awaits Leader Future

    Coalescer->>Benefits: Single Upstream GET /records (1 Call)
    Benefits-->>Coalescer: 200 OK (XML Data)
    
    Coalescer-->>Client A: Shared Unified Result
    Coalescer-->>Client B: Shared Unified Result
    Coalescer-->>Client C: Shared Unified Result
```

---

## 🔌 4. Circuit Breaker State Machine

Each source system is protected by an independent, zero-dependency state machine:

```mermaid
stateDiagram-v2
    [*] --> CLOSED : Initial Normal State
    
    CLOSED --> OPEN : Failures >= 3 Threshold
    note right of OPEN
        Fails fast immediately.
        Serves stale cache or partial response.
        Protects failing source from retry storms.
    end note
    
    OPEN --> HALF_OPEN : 15s Reset Cooldown Timer Expires
    note right of HALF_OPEN
        Sends 1 test probe request.
    end note
    
    HALF_OPEN --> CLOSED : Probe Succeeds
    HALF_OPEN --> OPEN : Probe Fails
```

---

## 🧠 5. Probabilistic Identity Matching Matrix

The Resident Index and Benefits Register do not share common primary keys (`R-10234` vs `NO/2019/4234`). Identity resolution normalizes text/addresses and applies weighted similarity scoring:

$$\text{Confidence Score} = (S_{\text{name}} \times 0.40) + (S_{\text{dob}} \times 0.30) + (S_{\text{addr}} \times 0.20) + (S_{\text{city}} \times 0.10)$$

```text
┌───────────────────────────┬────────┬────────────────────────────────────────┐
│ Matching Field            │ Weight │ Normalization Applied                  │
├───────────────────────────┼────────┼────────────────────────────────────────┤
│ Name Similarity           │ 40%    │ Lowercase, token order (LAST, First)   │
│ Date of Birth             │ 30%    │ Exact ISO YYYY-MM-DD match             │
│ Address Line              │ 20%    │ Ave → avenue, St → street, Rd → road   │
│ City / Town               │ 10%    │ Text similarity                        │
└───────────────────────────┴────────┴────────────────────────────────────────┘
```

### Confidence Tiers:
- **`>= 0.90` (AUTO MATCH / `matched`)**: Automatically merged into unified view.
- **`0.70 - 0.89` (POSSIBLE MATCH / `possible_match`)**: Merged with warning badge.
- **`< 0.70` (DO NOT MERGE / `unmatched`)**: Records remain separate.
- **Source Offline (`unavailable`)**: Set to `status: "unavailable"` with reason `benefits_source_unavailable` (never makes false identity claims).

---

## 📊 6. Explicit Degradation Matrix

| Scenario | HTTP Status | Resident Data | Benefits Data | Identity Match | UI Indicator |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Both Sources Healthy** | `200 OK` | ✅ Present | ✅ Present | `matched` (97%) | **HIGH CONFIDENCE** |
| **Benefits 40% Failure (No Cache)** | `200 OK` | ✅ Present | ❌ `null` | `unavailable` | **PARTIAL DATA (40% FAIL)** |
| **Benefits 40% Failure (Stale Cache)**| `200 OK` | ✅ Present | ⚠️ Stale Data | `matched` (Stale) | **STALE DATA (Bg Refreshing)** |
| **Circuit Breaker OPEN** | `200 OK` | ✅ Present | ⚠️ Stale / `null` | `unavailable` | **CIRCUIT BREAKER OPEN** |

> [!IMPORTANT]
> **No False Claims Policy**: When Benefits Register fails, the system **NEVER** displays `"No benefits found"`. It explicitly distinguishes **`NO DATA`** from **`SOURCE UNAVAILABLE`**.

---

## 💻 7. Tech Stack Overview

- **Backend**: Python 3.11, FastAPI, Pydantic v2, httpx (async), asyncio, standard library XML parsing.
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Lucide icons, Recharts.
- **Testing**: 11 unit & integration tests (`pytest`) passing 100%.
- **Orchestration**: `run_all.py` (Master All-In-One Runner), `run.ps1`, `run.sh`, `docker-compose.yml`.

---

## 📽 8. Judge Presentation Demo Script (Step-by-Step)

### Demo 1: Normal Search & Provenance
1. Open `http://localhost:5173` and search **`Maria Delgado`**.
2. Show unified profile, **97% High Confidence score**, and live latency telemetry.
3. Click **"Why do we know this?"** to demonstrate **Explainable Data Lineage**.

### Demo 2: Real 40% Failure Handling & Degradation
1. Perform consecutive searches under the real 40% failure condition.
2. Demonstrate automatic bounded retries, graceful degradation (HTTP 200 partial data), and explicit **`BENEFITS REGISTER TEMPORARILY UNAVAILABLE`** status.

### Demo 3: Singleflight Request Coalescing
1. Click **`Demo 2: Test 5x Concurrent Request Coalescing`** button.
2. Click **"View Request Incident Trace"** to show 5 concurrent requests coalesced into **1 single upstream HTTP call**.

### Demo 4: Automatic Background Recovery & Circuit Breaking
1. Show circuit breaker state transitioning (`CLOSED` -> `OPEN` -> `HALF-OPEN` -> `CLOSED`).
2. Show stale cache fallback automatically revalidating in the background without manual user refresh.
