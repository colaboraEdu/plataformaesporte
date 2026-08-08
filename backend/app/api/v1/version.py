"""Version, build info, and advanced health check endpoints."""

import os
import platform
import subprocess
import sys
from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(tags=["System"])
settings = get_settings()


def get_git_info() -> dict:
    """Get git commit and branch info."""
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL
        ).decode().strip()
    except Exception:
        commit = "unknown"

    try:
        branch = subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            stderr=subprocess.DEVNULL
        ).decode().strip()
    except Exception:
        branch = "unknown"

    return {"commit": commit, "branch": branch}


@router.get("/version")
async def version():
    """Get application version and build info."""
    git = get_git_info()
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "git": git,
        "python": sys.version,
        "platform": platform.platform(),
        "build_time": os.environ.get("BUILD_TIME", datetime.now(timezone.utc).isoformat()),
    }


@router.get("/ping")
async def ping():
    """Lightweight ping for load balancer health checks."""
    return {"ping": "pong", "timestamp": datetime.now(timezone.utc).isoformat()}


@router.get("/health/ready")
async def readiness_check():
    """Kubernetes readiness probe — checks all dependencies."""
    checks = {"database": False, "redis": False}

    # Database check
    try:
        from app.core.database import async_session_factory
        from sqlalchemy import text
        async with async_session_factory() as db:
            await db.execute(text("SELECT 1"))
            checks["database"] = True
    except Exception:
        pass

    # Redis check
    try:
        import redis.asyncio as redis
        r = redis.from_url(settings.REDIS_URL)
        await r.ping()
        checks["redis"] = True
        await r.close()
    except Exception:
        pass

    all_ready = all(checks.values())
    status_code = 200 if all_ready else 503

    from fastapi.responses import JSONResponse
    return JSONResponse(
        content={"status": "ready" if all_ready else "not_ready", "checks": checks},
        status_code=status_code,
    )


@router.post("/health/warmup")
async def warmup():
    """Post-deployment cache warming endpoint."""
    warmed = {}

    # Warm up catalog cache
    try:
        from app.services.catalog_service import CatalogService
        from app.core.database import async_session_factory
        async with async_session_factory() as db:
            service = CatalogService(db)
            await service.list_countries()
            await service.list_competitions()
            warmed["catalog"] = True
    except Exception as e:
        warmed["catalog"] = str(e)

    return {"status": "warmed", "services": warmed}
