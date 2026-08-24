import asyncio
import random
from typing import Callable, Any, Tuple, Optional
import httpx
from app.config import settings

class RetryManager:
    """
    Executes async functions with automatic retries, exponential backoff, and random jitter.
    Retries on transient errors: HTTP 500+, Timeout, ConnectError.
    """

    def __init__(
        self,
        max_attempts: int = settings.RETRY_MAX_ATTEMPTS,
        backoff_factor: float = settings.RETRY_BACKOFF_FACTOR,
    ):
        self.max_attempts = max_attempts
        self.backoff_factor = backoff_factor

    async def execute(
        self,
        func: Callable,
        *args,
        trace_callback: Optional[Callable[[str, str], None]] = None,
        **kwargs
    ) -> Tuple[Any, int, float]:
        """
        Returns (result, attempt_count, total_elapsed_ms)
        Raises Exception if all attempts fail.
        """
        start_time = asyncio.get_event_loop().time()
        last_exception = None

        for attempt in range(1, self.max_attempts + 1):
            try:
                if trace_callback and attempt > 1:
                    trace_callback(
                        f"Automatic retry attempt {attempt}/{self.max_attempts}",
                        f"Retrying execution after transient error"
                    )

                result = await func(*args, **kwargs)
                elapsed_ms = (asyncio.get_event_loop().time() - start_time) * 1000
                return result, attempt, elapsed_ms

            except (httpx.HTTPStatusError, httpx.TimeoutException, httpx.ConnectError, httpx.RequestError) as exc:
                last_exception = exc
                is_transient = False

                if isinstance(exc, httpx.HTTPStatusError):
                    if exc.response.status_code >= 500:
                        is_transient = True
                else:
                    is_transient = True  # Timeout or Connect error

                if not is_transient or attempt == self.max_attempts:
                    raise exc

                # Exponential backoff with jitter: backoff_factor * (2 ^ (attempt - 1)) + jitter
                delay = self.backoff_factor * (2 ** (attempt - 1)) + random.uniform(0, 0.1)
                if trace_callback:
                    trace_callback(
                        f"Transient error on attempt {attempt}",
                        f"Error: {str(exc)}. Waiting {round(delay, 3)}s before retry."
                    )
                await asyncio.sleep(delay)

            except Exception as exc:
                raise exc

        if last_exception:
            raise last_exception
        raise RuntimeError("Retry execution failed unexpectedly")
