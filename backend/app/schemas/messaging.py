"""Secure messaging schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel
from app.schemas.user import UserPublic


class AttachmentOut(ORMModel):
    id: int
    file_url: str
    file_name: str
    content_type: str
    size_bytes: int


class MessageOut(ORMModel):
    id: int
    conversation_id: int
    sender_id: int
    body: str | None = None
    ciphertext: str
    nonce: str | None = None
    is_encrypted: bool
    created_at: datetime
    attachments: list[AttachmentOut] = []


class ConversationOut(ORMModel):
    id: int
    subject: str
    is_group: bool
    last_message_at: datetime | None
    created_at: datetime
    participants: list[UserPublic] = []


class ConversationDetail(ConversationOut):
    messages: list[MessageOut] = []


class StartConversationRequest(BaseModel):
    participant_ids: list[int] = Field(min_length=1)
    subject: str = ""
    body: str


class SendMessageRequest(BaseModel):
    body: str | None = None
    ciphertext: str | None = None
    nonce: str | None = None
    is_encrypted: bool = False
    attachment_ids: list[int] = []
