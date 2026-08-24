import pytest
import asyncio
from app.services.request_coalescer import RequestCoalescer

@pytest.mark.asyncio
async def test_singleflight_request_coalescing():
    coalescer = RequestCoalescer()
    execution_counter = 0

    async def slow_upstream_work():
        nonlocal execution_counter
        execution_counter += 1
        await asyncio.sleep(0.1)
        return {"data": "shared_result", "count": execution_counter}

    # Fire 5 concurrent requests for the exact same key
    tasks = [
        coalescer.execute("test_key", slow_upstream_work)
        for _ in range(5)
    ]

    results = await asyncio.gather(*tasks)

    # 1. Upstream work must be executed EXACTLY ONCE
    assert execution_counter == 1

    # 2. All 5 callers must receive the EXACT same shared result
    for res, was_coalesced in results:
        assert res["data"] == "shared_result"
        assert res["count"] == 1

    # 3. Exactly 4 callers were coalesced
    assert coalescer.coalesced_count == 4
