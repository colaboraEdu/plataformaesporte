"""Prometheus metrics for observability."""

from prometheus_client import Counter, Histogram, Gauge, generate_latest
from fastapi import Request, Response
from app.core.config import get_settings

settings = get_settings()

# Request metrics
REQUEST_COUNT = Counter(
    "betvision_requests_total",
    "Total request count",
    ["method", "endpoint", "status"]
)

REQUEST_LATENCY = Histogram(
    "betvision_request_latency_seconds",
    "Request latency in seconds",
    ["method", "endpoint"]
)

# Business metrics
OPPORTUNITIES_GENERATED = Counter(
    "betvision_opportunities_total",
    "Total opportunities generated",
)

PREDICTIONS_MADE = Counter(
    "betvision_predictions_total",
    "Total predictions made",
    ["model"]
)

ACTIVE_USERS = Gauge(
    "betvision_active_users",
    "Number of active users"
)

DB_CONNECTIONS = Gauge(
    "betvision_db_connections",
    "Active database connections"
)


async def metrics_endpoint(request: Request) -> Response:
    """Expose Prometheus metrics."""
    return Response(content=generate_latest(), media_type="text/plain")
