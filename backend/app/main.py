"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import get_settings
from app.core.middleware import (
    ErrorHandlerMiddleware,
    RateLimitMiddleware,
    SecurityHeadersMiddleware,
)
from app.core.performance import CompressionMiddleware, CacheControlMiddleware
from app.core.shutdown import shutdown_handler
from app.core.request_id import (
    RequestIDMiddleware,
    ResponseTimeMiddleware,
    RateLimitHeadersMiddleware,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    # Startup
    shutdown_handler.register()
    # In future: initialize ML models, warm up caches
    yield
    # Shutdown
    # In future: close connections, cleanup


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Plataforma de inteligência esportiva — análise estatística, probabilidades e apostas de valor",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# Middleware (order matters: outer → inner)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(ResponseTimeMiddleware)
app.add_middleware(RateLimitHeadersMiddleware)
app.add_middleware(ErrorHandlerMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(CompressionMiddleware)
app.add_middleware(CacheControlMiddleware)
app.add_middleware(RateLimitMiddleware, requests=100, window=60)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*"] if settings.DEBUG else ["betvision.ai"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }


# Import and include routers
from app.api.v1.auth import router as auth_router
from app.api.v1.catalog import router as catalog_router
from app.api.v1.opportunities import router as opportunities_router
from app.api.v1.strategies import router as strategies_router
from app.api.v1.alerts import router as alerts_router
from app.api.v1.hermes import router as hermes_router
from app.api.v1.premium import router as premium_router
from app.api.v1.admin import router as admin_router
from app.api.v1.exports import router as exports_router
from app.api.v1.websocket import router as ws_router
from app.api.v1.graphql import graphql_app
from app.api.v1.reports import router as reports_router
from app.api.v1.payments import router as payments_router
from app.api.v1.health_dashboard import router as health_dashboard_router
from app.api.v1.oauth import router as oauth_router
from app.api.v1.apikeys import router as apikeys_router
from app.api.v1.advanced import router as advanced_router
from app.api.v1.pipeline import router as pipeline_router
from app.api.v1.version import router as version_router
from app.core.metrics import metrics_endpoint

app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(catalog_router, prefix=settings.API_V1_PREFIX)
app.include_router(opportunities_router, prefix=settings.API_V1_PREFIX)
app.include_router(strategies_router, prefix=settings.API_V1_PREFIX)
app.include_router(alerts_router, prefix=settings.API_V1_PREFIX)
app.include_router(hermes_router, prefix=settings.API_V1_PREFIX)
app.include_router(premium_router, prefix=settings.API_V1_PREFIX)
app.include_router(admin_router, prefix=settings.API_V1_PREFIX)
app.include_router(exports_router, prefix=settings.API_V1_PREFIX)
app.include_router(reports_router, prefix=settings.API_V1_PREFIX)
app.include_router(payments_router, prefix=settings.API_V1_PREFIX)
app.include_router(health_dashboard_router, prefix=settings.API_V1_PREFIX)
app.include_router(oauth_router, prefix=settings.API_V1_PREFIX)
app.include_router(apikeys_router, prefix=settings.API_V1_PREFIX)
app.include_router(advanced_router, prefix=settings.API_V1_PREFIX)
app.include_router(pipeline_router, prefix=settings.API_V1_PREFIX)

# System routes (no prefix)
app.include_router(version_router)

# WebSocket
app.include_router(ws_router)

# Prometheus metrics
@app.get("/metrics")
async def metrics(request: Request):
    return await metrics_endpoint(request)

# GraphQL
app.include_router(graphql_app, prefix="/graphql")
