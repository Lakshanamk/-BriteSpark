# AI Assistance Transparency Log (AI-USAGE.md)

This document details how Artificial Intelligence pair-programming assistance was utilized during the development of **No Wrong Door**.

---

## 1. Overview of AI Assistance
AI was used as a senior software architect and pair-programming assistant to accelerate project scaffold generation, mathematical similarity formulation, and comprehensive automated test suite creation.

---

## 2. Component Breakdown

| Component | AI Role | Human Verification & Code Review |
| :--- | :--- | :--- |
| **Mock Services (`services/`)** | Generated initial FastAPI mock servers for REST (8081) and XML (8082) APIs. | Verified XML element parsing and chaos mode route handlers. |
| **Source Adapters (`backend/app/adapters/`)** | Created httpx async HTTP client calls and standard library `xml.etree.ElementTree` parsing logic. | Confirmed timeout handling and connection cleanup. |
| **Circuit Breaker & Retry Engine** | Formulated exponential backoff algorithm with random jitter and `CLOSED/OPEN/HALF-OPEN` state machine. | Tested state transition boundaries via unit tests. |
| **Identity Matching Engine** | Implemented weighted similarity logic (Name 40%, DOB 30%, Address 20%, City 10%) and normalization rules (`Ave` -> `avenue`). | Verified string normalization edge cases and false-positive prevention. |
| **Frontend Operations Dashboard** | Generated React TypeScript components, Tailwind glassmorphism styles, and modal views. | Tested responsive UI layout, line provenance, and Resilience Lab controls. |
| **Request Coalescer (`backend/app/services/request_coalescer.py`)** | Implemented singleflight request coalescing pattern using `asyncio.Future` for concurrent queries. | Verified concurrent execution in `test_coalescing.py` unit test. |
| **Day 2 40% Failure Integration** | Updated Benefits Register launcher (`xml_service.py`) and source health telemetry. | Verified system resilience under real 40% random HTTP 500 failure rate. |
| **Automated Test Suite** | Generated 11 test cases in `pytest` covering request coalescing, graceful degradation, XML parsing, and circuit breakers. | Executed `py -m pytest -v` to ensure 100% test pass rate. |

---

## 3. Human Quality Assurance
- Every generated component was audited against explicit hackathon constraints.
- Verified that direct file reading (`_rest_data.json` or `_xml_data.json`) is strictly isolated to mock service processes. The unified API communicates strictly via HTTP endpoints.
- Confirmed zero false claims of "no benefits found" during source outage scenarios.
- Tested 5x concurrent requests for the same resident and verified singleflight request coalescing reduces upstream HTTP traffic to 1 request.

