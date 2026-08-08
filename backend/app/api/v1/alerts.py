"""Alerts and Notifications API endpoints."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_auth
from app.services.alert_service import AlertService

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.post("")
async def create_alert(
    name: str = Query(..., min_length=1),
    trigger_type: str = Query(..., description="new_opportunity, odd_above, odd_below, odd_change, match_start"),
    notify_email: bool = Query(False),
    notify_push: bool = Query(False),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Create a new alert."""
    service = AlertService(db)
    alert = await service.create_alert(
        user_id=uuid.UUID(user_id),
        data={
            "name": name,
            "trigger_type": trigger_type,
            "trigger_config": {},
            "notify_email": notify_email,
            "notify_push": notify_push,
        },
    )
    return {
        "id": str(alert.id),
        "name": alert.name,
        "trigger_type": alert.trigger_type,
        "is_active": alert.is_active,
        "created_at": alert.created_at.isoformat(),
    }


@router.get("")
async def list_alerts(
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """List all alerts for the current user."""
    service = AlertService(db)
    alerts = await service.list_alerts(uuid.UUID(user_id))
    return [
        {
            "id": str(a.id),
            "name": a.name,
            "trigger_type": a.trigger_type,
            "is_active": a.is_active,
            "notify_in_app": a.notify_in_app,
            "notify_email": a.notify_email,
            "notify_push": a.notify_push,
            "last_triggered_at": a.last_triggered_at.isoformat() if a.last_triggered_at else None,
            "created_at": a.created_at.isoformat(),
        }
        for a in alerts
    ]


@router.put("/{alert_id}/toggle")
async def toggle_alert(
    alert_id: uuid.UUID,
    active: bool = Query(True),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Activate or deactivate an alert."""
    service = AlertService(db)
    success = await service.toggle_alert(alert_id, uuid.UUID(user_id), active)
    if not success:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"message": f"Alert {'activated' if active else 'deactivated'}"}


@router.delete("/{alert_id}")
async def delete_alert(
    alert_id: uuid.UUID,
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Delete an alert."""
    service = AlertService(db)
    success = await service.delete_alert(alert_id, uuid.UUID(user_id))
    if not success:
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"message": "Alert deleted"}


# ── Notifications ────────────────────────────────────────────────────────

@router.get("/notifications")
async def list_notifications(
    unread_only: bool = Query(False),
    limit: int = Query(50, le=200),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """List notifications for the current user."""
    service = AlertService(db)
    notifications = await service.list_notifications(
        user_id=uuid.UUID(user_id),
        unread_only=unread_only,
        limit=limit,
    )
    return [
        {
            "id": str(n.id),
            "title": n.title,
            "body": n.body,
            "type": n.type,
            "channel": n.channel,
            "is_read": n.is_read,
            "priority": n.priority,
            "action_type": n.action_type,
            "action_payload": n.action_payload,
            "created_at": n.created_at.isoformat(),
        }
        for n in notifications
    ]


@router.put("/notifications/{notification_id}/read")
async def mark_read(
    notification_id: uuid.UUID,
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Mark a notification as read."""
    service = AlertService(db)
    success = await service.mark_as_read(notification_id, uuid.UUID(user_id))
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"message": "Marked as read"}


@router.put("/notifications/read-all")
async def mark_all_read(
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Mark all notifications as read."""
    service = AlertService(db)
    count = await service.mark_all_read(uuid.UUID(user_id))
    return {"message": f"{count} notifications marked as read"}


@router.get("/notifications/unread-count")
async def unread_count(
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Get unread notification count."""
    service = AlertService(db)
    count = await service.get_unread_count(uuid.UUID(user_id))
    return {"unread_count": count}
