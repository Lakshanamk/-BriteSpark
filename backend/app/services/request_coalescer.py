import asyncio
from typing import Dict, Any, Callable, Tuple, Awaitable

class RequestCoalescer:
    """
    Implements singleflight request coalescing pattern using asyncio.Future.
    Coalesces concurrent requests for identical resource keys into a single
    upstream execution, returning shared results to all callers.
    """

    def __init__(self):
        self._in_flight: Dict[str, asyncio.Future] = {}
        self._lock = asyncio.Lock()
        self.coalesced_count: int = 0

    async def execute(self, key: str, func: Callable[[], Awaitable[Any]]) -> Tuple[Any, bool]:
        """
        Executes func or awaits an existing in-flight task for key.
        Returns (result, was_coalesced)
        """
        async with self._lock:
            if key in self._in_flight:
                future = self._in_flight[key]
                self.coalesced_count += 1
                is_leader = False
            else:
                loop = asyncio.get_running_loop()
                future = loop.create_future()
                self._in_flight[key] = future
                is_leader = True

        if not is_leader:
            # Await the result of the leader request
            result = await future
            return result, True

        # Leader executes the actual request
        try:
            result = await func()
            future.set_result(result)
            return result, False
        except Exception as exc:
            future.set_exception(exc)
            raise exc
        finally:
            async with self._lock:
                if key in self._in_flight:
                    del self._in_flight[key]

request_coalescer = RequestCoalescer()
