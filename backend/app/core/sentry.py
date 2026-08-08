"""Sentry error tracking integration stub.

Production: pip install sentry-sdk and configure DSN.
MVP: structured logging with trace IDs.
"""

import traceback
import uuid
from datetime import datetime, timezone
from typing import Optional


class SentryStub:
    """Sentry-compatible error tracker for MVP.

    In production, replace with: import sentry_sdk; sentry_sdk.init(dsn=...)
    """

    def __init__(self):
        self.errors: list[dict] = []
        self.enabled = True

    def capture_exception(self, error: Exception, context: Optional[dict] = None):
        """Capture an exception with context."""
        error_id = str(uuid.uuid4())[:8]
        entry = {
            "error_id": error_id,
            "type": type(error).__name__,
            "message": str(error),
            "traceback": traceback.format_exc(),
            "context": context or {},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.errors.append(entry)
        # Keep last 500 errors
        if len(self.errors) > 500:
            self.errors = self.errors[-500:]
        return error_id

    def capture_message(self, message: str, level: str = "info"):
        """Capture a log message."""
        entry = {
            "error_id": str(uuid.uuid4())[:8],
            "type": "message",
            "message": message,
            "level": level,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.errors.append(entry)
        if len(self.errors) > 500:
            self.errors = self.errors[-500:]

    def get_recent_errors(self, limit: int = 20) -> list[dict]:
        return self.errors[-limit:]

    def get_error_count(self, minutes: int = 60) -> int:
        cutoff = datetime.now(timezone.utc).timestamp() - minutes * 60
        return sum(
            1 for e in self.errors
            if datetime.fromisoformat(e["timestamp"]).timestamp() > cutoff
        )


# Global sentry instance
sentry = SentryStub()
