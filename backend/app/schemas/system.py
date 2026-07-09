"""Notifications, audit, AI and settings schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel

from app.models.enums import (
    AIAssistantType,
    NotificationChannel,
    NotificationType,
)
from app.schemas.common import ORMModel


class NotificationOut(ORMModel):
    id: int
    type: NotificationType
    channel: NotificationChannel
    title: str
    body: str
    link: str | None
    data: dict
    is_read: bool
    created_at: datetime


class AuditLogOut(ORMModel):
    id: int
    actor_id: int | None
    action: str
    resource_type: str
    resource_id: str | None
    ip_address: str
    metadata_json: dict
    created_at: datetime


class AIMessageOut(ORMModel):
    id: int
    role: str
    content: str
    created_at: datetime


class AIConversationOut(ORMModel):
    id: int
    assistant: AIAssistantType
    title: str
    escalated: bool
    created_at: datetime
    messages: list[AIMessageOut] = []


class AIChatRequest(BaseModel):
    conversation_id: int | None = None
    message: str


class AIChatResponse(BaseModel):
    conversation_id: int
    reply: str
    escalated: bool = False
    suggestions: list[str] = []


class AdminAIRequest(BaseModel):
    """Structured request for the administrator productivity suite."""

    tool: str  # email | report | research | content | document | analytics
    prompt: str
    context: dict[str, Any] = {}
    conversation_id: int | None = None


class AdminAIResponse(BaseModel):
    conversation_id: int
    tool: str
    output: str
    citations: list[str] = []
    chart: dict | None = None


class SiteSettingOut(ORMModel):
    id: int
    key: str
    value: dict
    description: str
    is_public: bool


class SiteSettingUpdate(BaseModel):
    value: dict
    description: str | None = None
    is_public: bool | None = None


class EmailTemplateOut(ORMModel):
    id: int
    key: str
    name: str
    subject: str
    html_body: str
    is_active: bool


class EmailTemplateIn(BaseModel):
    key: str
    name: str
    subject: str
    html_body: str
    is_active: bool = True
