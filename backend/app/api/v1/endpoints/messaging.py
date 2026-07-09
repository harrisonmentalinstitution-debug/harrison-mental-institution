"""Secure messaging endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.common import Message as MessageSchema
from app.schemas.messaging import (
    ConversationDetail,
    ConversationOut,
    MessageOut,
    SendMessageRequest,
    StartConversationRequest,
)
from app.services import messaging_service

router = APIRouter(prefix="/messaging", tags=["Messaging"])


@router.get("/conversations", response_model=list[ConversationOut])
def list_conversations(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return messaging_service.list_conversations(db, user)


@router.post("/conversations", response_model=ConversationDetail, status_code=201)
def start_conversation(
    payload: StartConversationRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return messaging_service.start_conversation(
        db, user, payload.participant_ids, payload.subject, payload.body
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
def get_conversation(
    conversation_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return messaging_service.get_conversation(db, conversation_id, user)


@router.post("/conversations/{conversation_id}/messages", response_model=MessageOut, status_code=201)
def send_message(
    conversation_id: int,
    payload: SendMessageRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return messaging_service.send_message(
        db,
        conversation_id,
        user,
        body=payload.body,
        ciphertext=payload.ciphertext,
        nonce=payload.nonce,
        is_encrypted=payload.is_encrypted,
        attachment_ids=payload.attachment_ids,
    )


@router.post("/conversations/{conversation_id}/read", response_model=MessageSchema)
def mark_read(
    conversation_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    count = messaging_service.mark_read(db, conversation_id, user)
    return MessageSchema(message=f"Marked {count} message(s) as read.")
