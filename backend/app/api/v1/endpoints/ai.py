"""AI assistant endpoints: customer support + administrator productivity suite."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai import admin_assistant, support_assistant
from app.core.database import get_db
from app.core.deps import get_optional_user, require_permissions
from app.core.rbac import Permission
from app.models.enums import AIAssistantType
from app.models.system import AIConversation
from app.models.user import User
from app.schemas.system import (
    AdminAIRequest,
    AdminAIResponse,
    AIChatRequest,
    AIChatResponse,
    AIConversationOut,
)

router = APIRouter(prefix="/ai", tags=["AI"])


# --- Customer Support Assistant (public + authenticated) ------------------ #
@router.post("/support/chat", response_model=AIChatResponse)
def support_chat(
    payload: AIChatRequest,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    result = support_assistant.chat(db, user, payload.message, payload.conversation_id)
    return AIChatResponse(**result)


# --- Administrator AI Productivity Suite ---------------------------------- #
@router.post("/admin/run", response_model=AdminAIResponse)
def admin_run(
    payload: AdminAIRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions(Permission.AI_ADMIN_USE)),
):
    result = admin_assistant.run(
        db,
        user,
        tool=payload.tool,
        prompt=payload.prompt,
        context=payload.context,
        conversation_id=payload.conversation_id,
    )
    return AdminAIResponse(**result)


@router.get("/admin/conversations", response_model=list[AIConversationOut])
def admin_conversations(
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions(Permission.AI_ADMIN_USE)),
):
    return db.execute(
        select(AIConversation)
        .where(
            AIConversation.user_id == user.id,
            AIConversation.assistant == AIAssistantType.ADMIN,
        )
        .order_by(AIConversation.created_at.desc())
        .limit(50)
    ).scalars().all()


@router.get("/conversations/{conversation_id}", response_model=AIConversationOut)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_optional_user),
):
    convo = db.get(AIConversation, conversation_id)
    if not convo:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Conversation not found.")
    return convo
