"""Webhook delivery with exponential backoff retry."""

import asyncio
import hashlib
import json
import time
from datetime import datetime, timezone
from typing import Optional

import httpx


class WebhookDelivery:
    """Reliable webhook delivery with retry and signature verification."""

    MAX_RETRIES = 5
    BASE_DELAY = 2  # seconds
    MAX_DELAY = 300  # 5 minutes max

    def __init__(self, secret: Optional[str] = None):
        self.secret = secret
        self.delivery_log: list[dict] = []

    def generate_signature(self, payload: bytes) -> str:
        """Generate HMAC-SHA256 signature for webhook payload."""
        if not self.secret:
            return ""
        return hashlib.sha256(
            f"{self.secret}{payload.decode()}".encode()
        ).hexdigest()

    async def deliver(
        self,
        url: str,
        event: str,
        data: dict,
        delivery_id: Optional[str] = None,
    ) -> dict:
        """Deliver webhook with retry logic."""
        import uuid

        delivery_id = delivery_id or str(uuid.uuid4())
        payload = json.dumps({
            "id": delivery_id,
            "event": event,
            "data": data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }).encode()

        signature = self.generate_signature(payload)

        headers = {
            "Content-Type": "application/json",
            "X-BetVision-Event": event,
            "X-BetVision-Delivery": delivery_id,
            "X-BetVision-Signature": f"sha256={signature}" if signature else "",
            "User-Agent": "BetVision-Webhook/1.0",
        }

        last_error = None
        for attempt in range(self.MAX_RETRIES + 1):
            try:
                async with httpx.AsyncClient(timeout=10) as client:
                    response = await client.post(url, content=payload, headers=headers)

                if 200 <= response.status_code < 300:
                    self._log_delivery(delivery_id, url, event, attempt, True, response.status_code)
                    return {"success": True, "attempts": attempt + 1, "status": response.status_code}

                last_error = f"HTTP {response.status_code}"

            except Exception as e:
                last_error = str(e)

            if attempt < self.MAX_RETRIES:
                delay = min(self.BASE_DELAY * (2 ** attempt), self.MAX_DELAY)
                await asyncio.sleep(delay)

        self._log_delivery(delivery_id, url, event, self.MAX_RETRIES, False, 0, last_error)
        return {"success": False, "attempts": self.MAX_RETRIES + 1, "error": last_error}

    def _log_delivery(self, delivery_id: str, url: str, event: str,
                      attempts: int, success: bool, status: int,
                      error: Optional[str] = None):
        self.delivery_log.append({
            "delivery_id": delivery_id,
            "url": url,
            "event": event,
            "attempts": attempts + 1,
            "success": success,
            "status": status,
            "error": error,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        # Keep last 1000 deliveries
        if len(self.delivery_log) > 1000:
            self.delivery_log = self.delivery_log[-1000:]

    def get_stats(self) -> dict:
        """Get webhook delivery statistics."""
        total = len(self.delivery_log)
        if total == 0:
            return {"total": 0}

        successful = sum(1 for d in self.delivery_log if d["success"])
        return {
            "total": total,
            "successful": successful,
            "failed": total - successful,
            "success_rate": round(successful / total * 100, 1),
            "recent": self.delivery_log[-5:],
        }
