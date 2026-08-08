"""System Health Dashboard API."""

import asyncio
import time
from datetime import datetime, timezone

import redis.asyncio as redis
from fastapi import APIRouter
from sqlalchemy import text

from app.core.database import async_session_factory, engine
from app.core.config import get_settings

router = APIRouter(prefix="/health-dashboard", tags=["Health Dashboard"])
settings = get_settings()


@router.get("")
async def system_health():
    """Comprehensive system health check."""
    health = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "services": {},
        "overall": "healthy",
    }

    # Database check
    db_start = time.time()
    try:
        async with async_session_factory() as db:
            await db.execute(text("SELECT 1"))
            db_latency = round((time.time() - db_start) * 1000, 1)
            health["services"]["database"] = {"status": "healthy", "latency_ms": db_latency}
    except Exception as e:
        health["services"]["database"] = {"status": "unhealthy", "error": str(e)}
        health["overall"] = "degraded"

    # Redis check
    redis_start = time.time()
    try:
        r = redis.from_url(settings.REDIS_URL)
        await r.ping()
        redis_latency = round((time.time() - redis_start) * 1000, 1)
        health["services"]["redis"] = {"status": "healthy", "latency_ms": redis_latency}
        await r.close()
    except Exception as e:
        health["services"]["redis"] = {"status": "unhealthy", "error": str(e)}
        health["overall"] = "degraded"

    # Memory & connections
    try:
        async with async_session_factory() as db:
            result = await db.execute(text("SELECT count(*) FROM pg_stat_activity"))
            connections = result.scalar()
            health["services"]["database"]["connections"] = connections
    except Exception:
        pass

    # Application info
    health["application"] = {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
    }

    return health


@router.get("/stats")
async def system_stats():
    """Get system statistics."""
    stats = {}

    async with async_session_factory() as db:
        # User counts
        result = await db.execute(text("SELECT count(*) FROM \"user\""))
        stats["total_users"] = result.scalar() or 0

        result = await db.execute(text("SELECT count(*) FROM \"user\" WHERE is_active = true"))
        stats["active_users"] = result.scalar() or 0

        # Match counts
        result = await db.execute(text("SELECT count(*) FROM match"))
        stats["total_matches"] = result.scalar() or 0

        result = await db.execute(text("SELECT count(*) FROM match WHERE status = 'live'"))
        stats["live_matches"] = result.scalar() or 0

        # Odds counts
        result = await db.execute(text("SELECT count(*) FROM odds_snapshot"))
        stats["total_odds"] = result.scalar() or 0

        # Predictions
        result = await db.execute(text("SELECT count(*) FROM prediction"))
        stats["total_predictions"] = result.scalar() or 0

        # Opportunities
        result = await db.execute(text("SELECT count(*) FROM opportunity"))
        stats["total_opportunities"] = result.scalar() or 0

        # Subscriptions
        result = await db.execute(text("SELECT count(*) FROM subscription WHERE status = 'active'"))
        stats["active_subscriptions"] = result.scalar() or 0

    # Redis stats
    try:
        r = redis.from_url(settings.REDIS_URL)
        info = await r.info("stats")
        stats["redis"] = {
            "connected_clients": info.get("connected_clients", 0),
            "used_memory_mb": round(info.get("used_memory", 0) / 1024 / 1024, 1),
            "uptime_days": round(info.get("uptime_in_seconds", 0) / 86400, 1),
        }
        await r.close()
    except Exception:
        stats["redis"] = {"error": "unavailable"}

    return stats
