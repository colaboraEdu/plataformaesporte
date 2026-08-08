"""Performance optimization: compression, caching, bundle optimization."""

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable
import gzip
import time


class CompressionMiddleware(BaseHTTPMiddleware):
    """GZip compression for responses > 1KB."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)

        # Only compress text-based responses > 1KB
        content_type = response.headers.get("content-type", "")
        is_text = any(t in content_type for t in ["json", "text", "html", "xml", "javascript", "css"])

        if is_text and hasattr(response, "body") and len(response.body) > 1024:
            accept_encoding = request.headers.get("accept-encoding", "")
            if "gzip" in accept_encoding:
                compressed = gzip.compress(response.body)
                return Response(
                    content=compressed,
                    status_code=response.status_code,
                    headers={
                        **dict(response.headers),
                        "content-encoding": "gzip",
                        "content-length": str(len(compressed)),
                        "vary": "Accept-Encoding",
                    },
                )

        return response


class CacheControlMiddleware(BaseHTTPMiddleware):
    """Add Cache-Control headers based on endpoint patterns."""

    # Cache TTLs per path pattern (in seconds)
    CACHE_RULES = {
        "/api/v1/catalog/countries": 3600,      # 1 hour
        "/api/v1/catalog/competitions": 1800,    # 30 min
        "/api/v1/catalog/teams": 1800,
        "/api/v1/catalog/matches/today": 300,    # 5 min
        "/api/v1/catalog/matches/live": 30,      # 30 sec
        "/api/v1/opportunities": 120,             # 2 min
        "/api/v1/opportunities/dashboard": 60,    # 1 min
        "/health": 10,
        "/metrics": 10,
    }

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)

        # Only cache GET requests with 2xx status
        if request.method != "GET" or response.status_code >= 300:
            return response

        # Find matching cache rule
        path = request.url.path
        for pattern, ttl in self.CACHE_RULES.items():
            if path.startswith(pattern):
                response.headers["Cache-Control"] = f"public, max-age={ttl}"
                response.headers["CDN-Cache-Control"] = f"public, max-age={ttl * 2}"
                return response

        # Default: no cache for dynamic content
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        return response


class PerformanceMonitor:
    """Track performance metrics."""

    def __init__(self):
        self.metrics: dict[str, list[float]] = {}

    def record(self, endpoint: str, duration_ms: float):
        if endpoint not in self.metrics:
            self.metrics[endpoint] = []
        self.metrics[endpoint].append(duration_ms)
        # Keep last 1000 measurements
        if len(self.metrics[endpoint]) > 1000:
            self.metrics[endpoint] = self.metrics[endpoint][-1000:]

    def get_stats(self, endpoint: str) -> dict:
        values = self.metrics.get(endpoint, [])
        if not values:
            return {"count": 0}

        values.sort()
        return {
            "count": len(values),
            "p50_ms": round(values[len(values)//2], 1),
            "p95_ms": round(values[int(len(values)*0.95)], 1),
            "p99_ms": round(values[int(len(values)*0.99)], 1),
            "avg_ms": round(sum(values)/len(values), 1),
        }

    def get_all_stats(self) -> dict:
        return {ep: self.get_stats(ep) for ep in self.metrics}


# Global performance monitor
perf_monitor = PerformanceMonitor()
