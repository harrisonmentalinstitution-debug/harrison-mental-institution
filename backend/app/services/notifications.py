"""Notification service: create in-app notifications and dispatch email/SMS."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.enums import NotificationChannel, NotificationType
from app.models.system import Notification
from app.models.user import User
from app.services import email as email_service

logger = get_logger("app.notifications")


def notify(
    db: Session,
    *,
    user_id: int,
    type: NotificationType,
    title: str,
    body: str = "",
    link: str | None = None,
    data: dict | None = None,
    channels: list[NotificationChannel] | None = None,
    commit: bool = True,
) -> Notification:
    """Create an in-app notification and fan out to requested channels."""
    channels = channels or [NotificationChannel.IN_APP]

    notification = Notification(
        user_id=user_id,
        type=type,
        channel=NotificationChannel.IN_APP,
        title=title,
        body=body,
        link=link,
        data=data or {},
        delivered=True,
    )
    db.add(notification)

    if NotificationChannel.EMAIL in channels:
        user = db.get(User, user_id)
        if user:
            email_service.send_email(user.email, title, f"<p>{body}</p>")

    if NotificationChannel.SMS in channels:
        _send_sms(db, user_id, body)

    if commit:
        db.commit()
        db.refresh(notification)
    return notification


def _send_sms(db: Session, user_id: int, body: str) -> None:
    """Dispatch SMS via Twilio when configured, otherwise log."""
    from app.core.config import settings

    user = db.get(User, user_id)
    if not user or not user.phone:
        return
    if not settings.TWILIO_ACCOUNT_SID:
        logger.info("SMS (dev fallback) -> %s: %s", user.phone, body)
        return
    try:
        import httpx

        url = (
            f"https://api.twilio.com/2010-04-01/Accounts/"
            f"{settings.TWILIO_ACCOUNT_SID}/Messages.json"
        )
        httpx.post(
            url,
            data={
                "From": settings.TWILIO_FROM_NUMBER,
                "To": user.phone,
                "Body": body,
            },
            auth=(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN),
            timeout=15,
        )
    except Exception as exc:  # noqa: BLE001
        logger.error("Failed to send SMS: %s", exc)


def unread_count(db: Session, user_id: int) -> int:
    stmt = select(Notification).where(
        Notification.user_id == user_id, Notification.is_read.is_(False)
    )
    return len(db.execute(stmt).scalars().all())
