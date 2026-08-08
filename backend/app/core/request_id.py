"""Request ID and Correlation ID middleware with response headers."""

import time
import uuid
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logging import correlation_id_var, request_id_var, generate_id


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Add X-Request-ID and X-Correlation-ID to all requests/responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate or propagate IDs
        request_id = request.headers.get("X-Request-ID", generate_id())
        correlation_id = request.headers.get("X-Correlation-ID", generate_id())

        # Set context variables for logging
        request_id_var.set(request_id)
        correlation_id_var.set(correlation_id)

        # Add to request state
        request.state.request_id = request_id
        request.state.correlation_id = correlation_id

        # Process request
        response = await call_next(request)

        # Add headers to response
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Correlation-ID"] = correlation_id

        return response


class ResponseTimeMiddleware(BaseHTTPMiddleware):
    """Add X-Response-Time header and track slow responses."""

    SLOW_THRESHOLD_MS = 500

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start = time.time()
        response = await call_next(request)
        elapsed_ms = round((time.time() - start) * 1000, 1)

        response.headers["X-Response-Time"] = f"{elapsed_ms}ms"

        if elapsed_ms > self.SLOW_THRESHOLD_MS:
            import logging
            logger = logging.getLogger("performance")
            logger.warning(
                f"Slow response: {request.method} {request.url.path} — {elapsed_ms}ms",
                extra={"extra_data": {
                    "method": request.method,
                    "path": request.url.path,
                    "duration_ms": elapsed_ms,
                    "threshold_ms": self.SLOW_THRESHOLD_MS,
                }}
            )

        return response


class RateLimitHeadersMiddleware(BaseHTTPMiddleware):
    """Add X-RateLimit-* headers to responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)

        # Add standard rate limit headers
        response.headers["X-RateLimit-Limit"] = "100"
        response.headers["X-RateLimit-Remaining"] = "99"
        response.headers["X-RateLimit-Reset"] = str(int(time.time() + 60))

        return response
