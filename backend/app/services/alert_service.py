"""Alert and Notification service."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Alert, Notification
from app.models.user import User


class AlertService:
    """Manage user alerts and send notifications."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_alert(self, user_id: uuid.UUID, data: dict) -> Alert:
        alert = Alert(
            user_id=user_id,
            name=data["name"],
            trigger_type=data["trigger_type"],
            trigger_config=data.get("trigger_config", {}),
            notify_in_app=data.get("notify_in_app", True),
            notify_email=data.get("notify_email", False),
            notify_push=data.get("notify_push", False),
            notify_telegram=data.get("notify_telegram", False),
            notify_webhook=data.get("notify_webhook", False),
            webhook_url=data.get("webhook_url"),
        )
        self.db.add(alert)
        await self.db.flush()
        return alert

    async def list_alerts(self, user_id: uuid.UUID) -> list[Alert]:
        result = await self.db.execute(
            select(Alert)
            .where(Alert.user_id == user_id)
            .order_by(Alert.created_at.desc())
        )
        return list(result.scalars().all())

    async def toggle_alert(self, alert_id: uuid.UUID, user_id: uuid.UUID, active: bool) -> bool:
        result = await self.db.execute(
            select(Alert).where(Alert.id == alert_id, Alert.user_id == user_id)
        )
        alert = result.scalar_one_or_none()
        if alert:
            alert.is_active = active
            await self.db.flush()
            return True
        return False

    async def delete_alert(self, alert_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Alert).where(Alert.id == alert_id, Alert.user_id == user_id)
        )
        alert = result.scalar_one_or_none()
        if alert:
            await self.db.delete(alert)
            await self.db.flush()
            return True
        return False

    async def send_notification(
        self,
        user_id: uuid.UUID,
        title: str,
        body: str,
        notif_type: str = "system",
        channel: str = "in_app",
        priority: str = "normal",
        action_type: Optional[str] = None,
        action_payload: Optional[dict] = None,
    ) -> Notification:
        """Create and deliver a notification to a user."""
        notification = Notification(
            user_id=user_id,
            title=title,
            body=body,
            type=notif_type,
            channel=channel,
            priority=priority,
            action_type=action_type,
            action_payload=action_payload,
            is_delivered=True if channel == "in_app" else False,
        )
        self.db.add(notification)
        await self.db.flush()
        return notification

    async def list_notifications(
        self, user_id: uuid.UUID, unread_only: bool = False, limit: int = 50
    ) -> list[Notification]:
        query = (
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(Notification.created_at.desc())
            .limit(limit)
        )
        if unread_only:
            query = query.where(Notification.is_read == False)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def mark_as_read(self, notification_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Notification).where(
                Notification.id == notification_id,
                Notification.user_id == user_id,
            )
        )
        notif = result.scalar_one_or_none()
        if notif:
            notif.is_read = True
            notif.read_at = datetime.now(timezone.utc)
            await self.db.flush()
            return True
        return False

    async def mark_all_read(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            update(Notification)
            .where(Notification.user_id == user_id, Notification.is_read == False)
            .values(is_read=True, read_at=datetime.now(timezone.utc))
        )
        return result.rowcount

    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count(Notification.id)).where(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
        )
        return result.scalar() or 0
