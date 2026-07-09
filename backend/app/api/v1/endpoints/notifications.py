"""Notification endpoints."""
from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.exceptions import NotFoundError
from app.models.system import Notification
from app.models.user import User
from app.schemas.common import Message
from app.schemas.system import NotificationOut
from app.services import notifications as notif_service

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=list[NotificationOut])
def list_notifications(
    db: Session = Depends(get_db), user: User = Depends(get_current_user), unread_only: bool = False
):
    stmt = select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc())
    if unread_only:
        stmt = stmt.where(Notification.is_read.is_(False))
    return db.execute(stmt.limit(100)).scalars().all()


@router.get("/unread-count")
def unread_count(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"count": notif_service.unread_count(db, user.id)}


@router.post("/{notification_id}/read", response_model=Message)
def mark_read(notification_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    n = db.get(Notification, notification_id)
    if not n or n.user_id != user.id:
        raise NotFoundError("Notification not found.")
    n.is_read = True
    n.read_at = datetime.now(UTC)
    db.commit()
    return Message(message="Marked as read.")


@router.post("/read-all", response_model=Message)
def mark_all_read(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    notes = db.execute(
        select(Notification).where(Notification.user_id == user.id, Notification.is_read.is_(False))
    ).scalars().all()
    for n in notes:
        n.is_read = True
        n.read_at = datetime.now(UTC)
    db.commit()
    return Message(message=f"Marked {len(notes)} notification(s) as read.")
