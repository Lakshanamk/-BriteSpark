import asyncio
from datetime import datetime, timezone
import time
from typing import Dict, Any, Optional, List, Tuple
import httpx

from app.adapters.resident_index import ResidentIndexAdapter
from app.adapters.benefits_register import BenefitsRegisterAdapter
from app.services.retry_manager import RetryManager
from app.services.circuit_breaker import get_circuit_breaker
from app.services.cache_manager import cache_manager
from app.services.request_coalescer import request_coalescer
from app.services.deduplication import deduplicate_residents
from app.services.identity_matching import IdentityMatcher
from app.services.data_quality import calculate_data_quality
from app.services.source_health import source_health_tracker
from app.services.trace_manager import RequestTracer
from app.models.schemas import (
    UnifiedResidentResponse,
    ResidentRecord,
    BenefitRecord,
    IdentityMatchResult,
    SourceDetail,
    SourcesStatus,
    DataQuality,
    DataLineageField,
    ResidentSearchResponse,
    ResidentSearchResultItem
)

class AggregationService:
    def __init__(self):
        self.resident_adapter = ResidentIndexAdapter()
        self.benefits_adapter = BenefitsRegisterAdapter()
        self.retry_manager = RetryManager()

    async def _fetch_resident_data(
        self,
        resident_id: Optional[str],
        query: Optional[str],
        tracer: RequestTracer,
        client: httpx.AsyncClient
    ) -> Tuple[Optional[Dict[str, Any]], List[Dict[str, Any]], SourceDetail]:
        source_name = "resident_index"
        cb = get_circuit_breaker(source_name)
        tracer.add_step("Resident Index Request", f"Checking circuit state: {cb.state.value}")

        if not cb.allow_request():
            tracer.add_step("Circuit Breaker OPEN", "Resident Index circuit is open. Checking cache.")
            cached, status, age_sec, formatted_t = cache_manager.get(f"res_{resident_id or query}")
            if cached and status in ("FRESH", "STALE"):
                tracer.add_step("Cache Hit", f"Returned cached resident data ({status}, age {age_sec}s)")
                return cached.get("single"), cached.get("list", []), SourceDetail(
                    status="available" if status == "FRESH" else "degraded",
                    stale=(status == "STALE"),
                    error="Circuit open - serving cache",
                    circuit_state=cb.state.value
                )
            return None, [], SourceDetail(
                status="unavailable",
                error="Circuit breaker OPEN",
                circuit_state=cb.state.value
            )

        start_t = time.time()
        try:
            def trace_callback(step: str, detail: str):
                tracer.add_step(f"Resident Index: {step}", detail)

            async def _do_fetch():
                if resident_id:
                    res = await self.resident_adapter.get_by_id(resident_id, client=client)
                    return res, [res] if res else []
                else:
                    items = await self.resident_adapter.search(query, client=client)
                    deduped = deduplicate_residents(items)
                    return (deduped[0] if deduped else None), deduped

            (single, items), attempts, elapsed = await self.retry_manager.execute(
                _do_fetch,
                trace_callback=trace_callback
            )
            latency = round(elapsed, 2)
            cb.record_success()
            source_health_tracker.record_request(source_name, True, latency, retries=attempts - 1)

            cache_data = {"single": single, "list": items}
            cache_manager.set(f"res_{resident_id or query}", cache_data)
            tracer.add_step("Resident Index Success", f"Fetched {len(items)} record(s) in {latency}ms (attempts: {attempts})")

            return single, items, SourceDetail(
                status="available",
                latency_ms=latency,
                stale=False,
                circuit_state=cb.state.value
            )

        except Exception as exc:
            latency = round((time.time() - start_t) * 1000, 2)
            cb.record_failure()
            source_health_tracker.record_request(source_name, False, latency)
            tracer.add_step("Resident Index Error", f"Failed after retries: {str(exc)}")

            # Fallback to stale cache if available
            cached, status, age_sec, formatted_t = cache_manager.get(f"res_{resident_id or query}")
            if cached and status in ("FRESH", "STALE"):
                tracer.add_step("Cache Fallback", f"Serving stale cache due to failure (age {age_sec}s)")
                return cached.get("single"), cached.get("list", []), SourceDetail(
                    status="degraded",
                    latency_ms=latency,
                    stale=True,
                    error=f"Source failure ({str(exc)}) - serving cached data",
                    circuit_state=cb.state.value
                )

            return None, [], SourceDetail(
                status="unavailable",
                latency_ms=latency,
                error=f"Source failure: {str(exc)}",
                circuit_state=cb.state.value
            )

    async def _fetch_benefits_data(
        self,
        query: Optional[str],
        tracer: RequestTracer,
        client: httpx.AsyncClient
    ) -> Tuple[List[Dict[str, Any]], SourceDetail]:
        source_name = "benefits_register"
        cb = get_circuit_breaker(source_name)
        cache_key = f"ben_{query}"

        tracer.add_step("Benefits Register Request", f"Checking circuit state: {cb.state.value}")

        if not cb.allow_request():
            tracer.add_step("Circuit Breaker OPEN", "Benefits Register circuit is OPEN. Bypassing upstream call.")
            cached, status, age_sec, formatted_t = cache_manager.get(cache_key)
            if cached and status in ("FRESH", "STALE"):
                tracer.add_step("Cache Hit (Circuit Open)", f"Returned cached benefits ({status}, age {age_sec}s, updated {formatted_t})")
                return cached, SourceDetail(
                    status="available" if status == "FRESH" else "degraded",
                    stale=(status == "STALE"),
                    error=f"Circuit open - serving cache (updated {formatted_t})",
                    circuit_state=cb.state.value
                )
            return [], SourceDetail(
                status="unavailable",
                error="Circuit breaker OPEN (Benefits Register unavailable)",
                circuit_state=cb.state.value
            )

        # Singleflight Request Coalescing execution
        async def _singleflight_fetch_work():
            start_t = time.time()
            try:
                def trace_cb(step: str, detail: str):
                    tracer.add_step(f"Benefits Register: {step}", detail)

                async def _do_http_call():
                    if query:
                        return await self.benefits_adapter.search(query, client=client)
                    return await self.benefits_adapter.get_all_records(client=client)

                records, attempts, elapsed = await self.retry_manager.execute(
                    _do_http_call,
                    trace_callback=trace_cb
                )
                latency = round(elapsed, 2)
                cb.record_success()
                source_health_tracker.record_request(source_name, True, latency, retries=attempts - 1)
                cache_manager.set(cache_key, records)

                return records, SourceDetail(
                    status="available",
                    latency_ms=latency,
                    stale=False,
                    circuit_state=cb.state.value
                ), attempts

            except Exception as exc:
                latency = round((time.time() - start_t) * 1000, 2)
                is_timeout = isinstance(exc, httpx.TimeoutException)
                cb.record_failure()
                source_health_tracker.record_request(source_name, False, latency, is_timeout=is_timeout)

                cached, status, age_sec, formatted_t = cache_manager.get(cache_key)
                if cached and status in ("FRESH", "STALE"):
                    # Trigger background revalidation attempt asynchronously
                    async def _bg_revalidate():
                        async with httpx.AsyncClient(timeout=3.0) as bg_client:
                            recs = await self.benefits_adapter.search(query, client=bg_client) if query else await self.benefits_adapter.get_all_records(client=bg_client)
                            cache_manager.set(cache_key, recs)
                            cb.record_success()

                    cache_manager.trigger_background_refresh(cache_key, _bg_revalidate)

                    return cached, SourceDetail(
                        status="degraded",
                        latency_ms=latency,
                        stale=True,
                        error=f"Benefits source failure ({str(exc)}) - serving stale cache (updated {formatted_t})",
                        circuit_state=cb.state.value
                    ), 3

                return [], SourceDetail(
                    status="unavailable",
                    latency_ms=latency,
                    error=f"Benefits source unavailable: {str(exc)}",
                    circuit_state=cb.state.value
                ), 3

        (records, source_detail, attempts), was_coalesced = await request_coalescer.execute(
            cache_key,
            _singleflight_fetch_work
        )

        if was_coalesced:
            tracer.add_step("Request Coalesced (Singleflight)", f"Reused in-flight upstream Benefits request for key '{cache_key}'")
        else:
            tracer.add_step(
                "Benefits Register Completed",
                f"Status: {source_detail.status}, Latency: {source_detail.latency_ms or 0}ms, Attempts: {attempts}"
            )

        return records, source_detail

    def _build_lineage(
        self,
        resident_dict: Optional[Dict[str, Any]],
        benefit_dict: Optional[Dict[str, Any]],
        res_source_detail: SourceDetail,
        ben_source_detail: SourceDetail,
        id_confidence: float
    ) -> Dict[str, DataLineageField]:
        lineage = {}
        now_iso = datetime.now(timezone.utc).isoformat()

        if resident_dict:
            res_status = "Stale" if res_source_detail.stale else "Fresh"
            lineage["first_name"] = DataLineageField(
                value=resident_dict.get("first_name"),
                source="Resident Index",
                retrieved_at=now_iso,
                status=res_status,
                confidence=1.0
            )
            lineage["last_name"] = DataLineageField(
                value=resident_dict.get("last_name"),
                source="Resident Index",
                retrieved_at=now_iso,
                status=res_status,
                confidence=1.0
            )
            lineage["date_of_birth"] = DataLineageField(
                value=resident_dict.get("date_of_birth"),
                source="Resident Index",
                retrieved_at=now_iso,
                status=res_status,
                confidence=1.0
            )
            if resident_dict.get("address"):
                lineage["address"] = DataLineageField(
                    value=resident_dict.get("address"),
                    source="Resident Index",
                    retrieved_at=now_iso,
                    status=res_status,
                    confidence=1.0
                )
            if resident_dict.get("phone"):
                lineage["phone"] = DataLineageField(
                    value=resident_dict.get("phone"),
                    source="Resident Index",
                    retrieved_at=now_iso,
                    status=res_status,
                    confidence=1.0
                )

        if benefit_dict:
            ben_status = "Stale" if ben_source_detail.stale else "Fresh"
            lineage["benefit_code"] = DataLineageField(
                value=benefit_dict.get("benefit_code"),
                source="Benefits Register",
                retrieved_at=now_iso,
                status=ben_status,
                confidence=id_confidence
            )
            lineage["reference"] = DataLineageField(
                value=benefit_dict.get("reference"),
                source="Benefits Register",
                retrieved_at=now_iso,
                status=ben_status,
                confidence=id_confidence
            )
            lineage["review_due"] = DataLineageField(
                value=benefit_dict.get("review_due"),
                source="Benefits Register",
                retrieved_at=now_iso,
                status=ben_status,
                confidence=id_confidence
            )

        return lineage

    async def get_unified_resident(self, resident_id: str) -> UnifiedResidentResponse:
        tracer = RequestTracer()
        tracer.add_step("Request Received", f"Fetching resident record for ID: {resident_id}")

        async with httpx.AsyncClient(timeout=10.0) as client:
            res_dict, _, res_source = await self._fetch_resident_data(resident_id, None, tracer, client)

            if not res_dict:
                query_term = resident_id
            else:
                query_term = res_dict.get("first_name", resident_id)

            ben_records, ben_source = await self._fetch_benefits_data(query_term, tracer, client)

        tracer.add_step("Identity Resolution", f"Comparing resident with {len(ben_records)} benefit record(s)")

        best_benefit = None
        best_id_match = None
        best_confidence = 0.0

        if res_dict and ben_records:
            for b in ben_records:
                status, confidence, method, reasons = IdentityMatcher.match_resident_and_benefit(res_dict, b)
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_id_match = IdentityMatchResult(
                        status=status,
                        confidence=confidence,
                        method=method,
                        reasons=reasons
                    )
                    if confidence >= 0.70:
                        best_benefit = b

        if not ben_records and ben_source.status != "available" and not ben_source.stale:
            # Source unavailable and no cache -> explicit unavailable identity match
            best_id_match = IdentityMatchResult(
                status="unavailable",
                confidence=0.0,
                method="benefits_source_unavailable",
                reasons=["Benefits Register source system unavailable (40% Day 2 failure condition)"]
            )
            tracer.add_step("Identity Resolution Safe Exit", "Benefits Register unavailable. Marked identity match status as 'unavailable'.")
        else:
            tracer.add_step(
                "Identity Match Computed",
                f"Status: {best_id_match.status if best_id_match else 'no_match'}, Confidence: {best_confidence}"
            )

        # Build Data Quality
        dq_dict = calculate_data_quality(
            res_dict,
            best_benefit,
            best_confidence,
            res_source.status,
            ben_source.status,
            res_source.stale or ben_source.stale
        )
        data_quality = DataQuality(**dq_dict)

        # Build Lineage
        lineage = self._build_lineage(res_dict, best_benefit, res_source, ben_source, best_confidence)

        tracer.add_step("Unified Response Ready", "Assembled unified resident response object")

        return UnifiedResidentResponse(
            resident=ResidentRecord(**res_dict) if res_dict else None,
            benefits=BenefitRecord(**best_benefit) if best_benefit else None,
            identity_match=best_id_match,
            sources=SourcesStatus(resident_index=res_source, benefits_register=ben_source),
            data_quality=data_quality,
            lineage=lineage,
            trace=tracer.get_trace()
        )

    async def search_residents(self, query: str) -> ResidentSearchResponse:
        tracer = RequestTracer()
        tracer.add_step("Search Received", f"Executing unified search for query: '{query}'")

        async with httpx.AsyncClient(timeout=10.0) as client:
            res_task = self._fetch_resident_data(None, query, tracer, client)
            ben_task = self._fetch_benefits_data(query, tracer, client)

            (single_res, res_list, res_source), (ben_records, ben_source) = await asyncio.gather(res_task, ben_task)

        tracer.add_step("Deduplication & Search Assembly", f"Processing {len(res_list)} resident(s) and {len(ben_records)} benefit(s)")

        search_results = []
        for r in res_list:
            best_benefit = None
            best_id_match = None
            best_confidence = 0.0

            for b in ben_records:
                status, confidence, method, reasons = IdentityMatcher.match_resident_and_benefit(r, b)
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_id_match = IdentityMatchResult(
                        status=status,
                        confidence=confidence,
                        method=method,
                        reasons=reasons
                    )
                    if confidence >= 0.70:
                        best_benefit = b

            if not ben_records and ben_source.status != "available" and not ben_source.stale:
                best_id_match = IdentityMatchResult(
                    status="unavailable",
                    confidence=0.0,
                    method="benefits_source_unavailable",
                    reasons=["Benefits Register source system unavailable (40% Day 2 failure condition)"]
                )

            dq = calculate_data_quality(r, best_benefit, best_confidence, res_source.status, ben_source.status, res_source.stale or ben_source.stale)

            search_results.append(ResidentSearchResultItem(
                resident=ResidentRecord(**r),
                benefits=BenefitRecord(**best_benefit) if best_benefit else None,
                identity_match=best_id_match,
                data_quality_score=dq["overall_confidence"]
            ))

        return ResidentSearchResponse(
            query=query,
            total=len(search_results),
            results=search_results,
            sources_status=SourcesStatus(resident_index=res_source, benefits_register=ben_source)
        )

aggregation_service = AggregationService()
