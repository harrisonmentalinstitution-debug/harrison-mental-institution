"""Generic file upload endpoints (avatars, message attachments)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.exceptions import ValidationError
from app.models.messaging import MessageAttachment
from app.models.user import User
from app.services.storage import storage

router = APIRouter(prefix="/uploads", tags=["Uploads"])

MAX_BYTES = 25 * 1024 * 1024
ALLOWED = {
    "image/png", "image/jpeg", "image/gif", "image/webp",
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
}


@router.post("/avatar")
async def upload_avatar(
    file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    data = await file.read()
    if len(data) > MAX_BYTES:
        raise ValidationError("File too large (max 25MB).")
    if file.content_type not in ALLOWED:
        raise ValidationError("Unsupported file type.")
    url = storage.save(data, file.filename or "avatar", file.content_type, "avatars")
    user.avatar_url = url
    db.commit()
    return {"url": url}


@router.post("/attachment")
async def upload_attachment(
    file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    data = await file.read()
    if len(data) > MAX_BYTES:
        raise ValidationError("File too large (max 25MB).")
    if file.content_type not in ALLOWED:
        raise ValidationError("Unsupported file type.")
    url = storage.save(data, file.filename or "file", file.content_type, "attachments")
    attachment = MessageAttachment(
        message_id=None,  # linked when message is sent
        file_url=url,
        file_name=file.filename or "file",
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(data),
    )
    # message_id is non-nullable in FK but we allow orphan until linked; use a staging row
    db.add(attachment)
    db.flush()
    db.commit()
    return {"id": attachment.id, "url": url, "file_name": attachment.file_name}
