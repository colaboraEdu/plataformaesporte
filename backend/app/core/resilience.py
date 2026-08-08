"""Resilience patterns: Circuit Breaker, Retry, Fallback."""

import asyncio
import time
from enum import Enum
from functools import wraps
from typing import Any, Callable, Optional


class CircuitState(Enum):
    CLOSED = "closed"        # Normal operation
    OPEN = "open"            # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if service recovered


class CircuitBreaker:
    """Circuit breaker pattern for external service calls."""

    def __init__(self, name: str, failure_threshold: int = 5,
                 recovery_timeout: float = 60.0, half_open_max: int = 3):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max = half_open_max

        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time: float = 0
        self.half_open_successes = 0
        self.total_failures = 0
        self.total_successes = 0

    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function with circuit breaker protection."""
        if self.state == CircuitState.OPEN:
            if time.time() - self.last_failure_time > self.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
                self.half_open_successes = 0
            else:
                raise CircuitBreakerOpenError(
                    f"Circuit '{self.name}' is OPEN. "
                    f"Retry in {self.recovery_timeout - (time.time() - self.last_failure_time):.0f}s"
                )

        try:
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)

            self._on_success()
            return result

        except Exception as e:
            self._on_failure()
            raise e

    def _on_success(self):
        self.total_successes += 1
        if self.state == CircuitState.HALF_OPEN:
            self.half_open_successes += 1
            if self.half_open_successes >= self.half_open_max:
                self.state = CircuitState.CLOSED
                self.failure_count = 0
        else:
            self.failure_count = 0

    def _on_failure(self):
        self.total_failures += 1
        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.OPEN
        elif self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN

    def get_stats(self) -> dict:
        return {
            "name": self.name,
            "state": self.state.value,
            "failure_count": self.failure_count,
            "total_failures": self.total_failures,
            "total_successes": self.total_successes,
            "last_failure": self.last_failure_time,
        }


class CircuitBreakerOpenError(Exception):
    pass


# Global circuit breakers
circuit_breakers: dict[str, CircuitBreaker] = {
    "odds_provider": CircuitBreaker("odds_provider", failure_threshold=3, recovery_timeout=30),
    "email_service": CircuitBreaker("email_service", failure_threshold=5, recovery_timeout=120),
    "redis_cache": CircuitBreaker("redis_cache", failure_threshold=5, recovery_timeout=30),
    "database": CircuitBreaker("database", failure_threshold=3, recovery_timeout=15),
}


async def with_retry(func: Callable, max_retries: int = 3,
                     base_delay: float = 1.0, backoff: float = 2.0,
                     exceptions: tuple = (Exception,)) -> Any:
    """Execute function with exponential backoff retry."""
    last_exception = None

    for attempt in range(max_retries + 1):
        try:
            if asyncio.iscoroutinefunction(func):
                return await func()
            return func()
        except exceptions as e:
            last_exception = e
            if attempt < max_retries:
                delay = base_delay * (backoff ** attempt)
                await asyncio.sleep(delay)

    raise last_exception or Exception("Max retries exceeded")


class FallbackExecutor:
    """Execute with fallback chain."""

    def __init__(self):
        self.fallbacks: list[Callable] = []

    def add_fallback(self, func: Callable):
        self.fallbacks.append(func)
        return self

    async def execute(self, primary: Callable, *args, **kwargs) -> Any:
        """Try primary, then fallbacks in order."""
        try:
            if asyncio.iscoroutinefunction(primary):
                return await primary(*args, **kwargs)
            return primary(*args, **kwargs)
        except Exception as e:
            for fallback in self.fallbacks:
                try:
                    if asyncio.iscoroutinefunction(fallback):
                        return await fallback(*args, **kwargs)
                    return fallback(*args, **kwargs)
                except Exception:
                    continue
            raise e


# Convenience functions
async def resilient_call(cb_name: str, func: Callable, *args,
                         max_retries: int = 2, **kwargs) -> Any:
    """Call with circuit breaker + retry protection."""
    cb = circuit_breakers.get(cb_name, CircuitBreaker(cb_name))

    async def wrapped():
        return await with_retry(lambda: func(*args, **kwargs), max_retries=max_retries)

    return await cb.call(wrapped)
