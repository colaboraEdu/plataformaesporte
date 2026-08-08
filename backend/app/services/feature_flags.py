"""Feature flags system for gradual rollouts and A/B testing."""

from datetime import datetime, timezone
from typing import Any, Optional

# In-memory feature flags (use DB/Redis in production)
FLAGS: dict[str, dict] = {
    "advanced_filters": {
        "enabled": True,
        "description": "Filtros avançados de busca",
        "rollout_pct": 100,
        "plans": ["premium-monthly", "premium-yearly", "enterprise"],
        "created_at": "2026-08-01T00:00:00Z",
    },
    "odds_comparison": {
        "enabled": True,
        "description": "Comparador de odds entre bookmakers",
        "rollout_pct": 100,
        "plans": ["premium-monthly", "premium-yearly", "enterprise"],
        "created_at": "2026-08-01T00:00:00Z",
    },
    "monte_carlo": {
        "enabled": True,
        "description": "Simulador Monte Carlo",
        "rollout_pct": 100,
        "plans": ["premium-monthly", "premium-yearly", "enterprise"],
        "created_at": "2026-08-01T00:00:00Z",
    },
    "hermes_agent": {
        "enabled": True,
        "description": "Hermes AI Assistant",
        "rollout_pct": 80,
        "plans": ["premium-monthly", "premium-yearly", "enterprise"],
        "created_at": "2026-08-01T00:00:00Z",
    },
    "multi_bet_builder": {
        "enabled": False,
        "description": "Construtor de múltiplas cross-match",
        "rollout_pct": 0,
        "plans": ["premium-monthly", "premium-yearly", "enterprise"],
        "created_at": "2026-08-01T00:00:00Z",
    },
    "social_login": {
        "enabled": True,
        "description": "Login social (Google OAuth)",
        "rollout_pct": 100,
        "plans": ["free", "premium-monthly", "premium-yearly", "enterprise"],
        "created_at": "2026-08-01T00:00:00Z",
    },
    "push_notifications": {
        "enabled": True,
        "description": "Push notifications via Web Push API",
        "rollout_pct": 50,
        "plans": ["premium-monthly", "premium-yearly", "enterprise"],
        "created_at": "2026-08-01T00:00:00Z",
    },
    "telegram_alerts": {
        "enabled": True,
        "description": "Alertas via Telegram Bot",
        "rollout_pct": 100,
        "plans": ["premium-monthly", "premium-yearly", "enterprise"],
        "created_at": "2026-08-01T00:00:00Z",
    },
}


def is_enabled(flag_name: str, user_id: Optional[str] = None, plan: str = "free") -> bool:
    """Check if a feature flag is enabled for a user."""
    flag = FLAGS.get(flag_name)
    if not flag:
        return False

    if not flag["enabled"]:
        return False

    # Check plan access
    if plan not in flag["plans"]:
        return False

    # Check rollout percentage (deterministic based on user_id)
    if user_id and flag["rollout_pct"] < 100:
        import hashlib
        hash_val = int(hashlib.md5(f"{flag_name}:{user_id}".encode()).hexdigest()[:8], 16)
        if (hash_val % 100) >= flag["rollout_pct"]:
            return False

    return True


def get_all_flags(user_id: Optional[str] = None, plan: str = "free") -> dict[str, bool]:
    """Get all feature flags for a user."""
    return {name: is_enabled(name, user_id, plan) for name in FLAGS}


def set_flag(flag_name: str, enabled: bool, rollout_pct: Optional[int] = None) -> bool:
    """Update a feature flag."""
    if flag_name not in FLAGS:
        return False
    FLAGS[flag_name]["enabled"] = enabled
    if rollout_pct is not None:
        FLAGS[flag_name]["rollout_pct"] = rollout_pct
    return True


def create_flag(name: str, description: str, plans: list[str], rollout_pct: int = 0) -> dict:
    """Create a new feature flag."""
    FLAGS[name] = {
        "enabled": False,
        "description": description,
        "rollout_pct": rollout_pct,
        "plans": plans,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return FLAGS[name]
