"""Celery worker for scheduled/background tasks (reminders, digests)."""
from __future__ import annotations

from datetime import UTC

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.logging import configure_logging, get_logger

configure_logging()
logger = get_logger("app.worker")

celery_app = Celery(
    "harrison",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    beat_schedule={
        "appointment-reminders": {
            "task": "app.worker.send_appointment_reminders",
            "schedule": crontab(minute="*/30"),
        },
        "publish-scheduled-posts": {
            "task": "app.worker.publish_scheduled_posts",
            "schedule": crontab(minute="*/15"),
        },
    },
)


@celery_app.task(name="app.worker.send_appointment_reminders")
def send_appointment_reminders() -> int:
    from app.services import appointment_service

    db = SessionLocal()
    try:
        count = appointment_service.send_due_reminders(db)
        logger.info("Sent %s appointment reminder(s).", count)
        return count
    finally:
        db.close()


@celery_app.task(name="app.worker.publish_scheduled_posts")
def publish_scheduled_posts() -> int:
    from datetime import datetime

    from sqlalchemy import select

    from app.models.content import BlogPost
    from app.models.enums import BlogStatus

    db = SessionLocal()
    try:
        now = datetime.now(UTC)
        due = db.execute(
            select(BlogPost).where(
                BlogPost.status == BlogStatus.SCHEDULED,
                BlogPost.scheduled_for.is_not(None),
                BlogPost.scheduled_for <= now,
            )
        ).scalars().all()
        for post in due:
            post.status = BlogStatus.PUBLISHED
            post.published_at = now
        db.commit()
        logger.info("Published %s scheduled post(s).", len(due))
        return len(due)
    finally:
        db.close()
