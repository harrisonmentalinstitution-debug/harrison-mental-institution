"""Secure messaging service."""
from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.enums import NotificationType
from app.models.messaging import (
    Conversation,
    Message,
    MessageAttachment,
    MessageReceipt,
    conversation_participants,
)
from app.models.user import User
from app.services import notifications as notif_service


def _ensure_participant(db: Session, conversation: Conversation, user_id: int) -> None:
    ids = {p.id for p in conversation.participants}
    if user_id not in ids:
        raise PermissionDeniedError("You are not a participant of this conversation.")


def start_conversation(
    db: Session, creator: User, participant_ids: list[int], subject: str, body: str
) -> Conversation:
    participant_ids = sorted(set(participant_ids) | {creator.id})
    users = db.execute(select(User).where(User.id.in_(participant_ids))).scalars().all()
    if len(users) != len(participant_ids):
        raise NotFoundError("One or more participants were not found.")

    conversation = Conversation(
        subject=subject or "Conversation",
        is_group=len(participant_ids) > 2,
        created_by=creator.id,
    )
    conversation.participants = users
    db.add(conversation)
    db.flush()
    _post(db, conversation, creator, body=body)
    db.commit()
    db.refresh(conversation)
    return conversation


def _post(
    db: Session,
    conversation: Conversation,
    sender: User,
    *,
    body: str | None = None,
    ciphertext: str | None = None,
    nonce: str | None = None,
    is_encrypted: bool = False,
    attachment_ids: list[int] | None = None,
) -> Message:
    message = Message(
        conversation_id=conversation.id,
        sender_id=sender.id,
        body=None if is_encrypted else body,
        ciphertext=ciphertext or (body or ""),
        nonce=nonce,
        is_encrypted=is_encrypted,
    )
    db.add(message)
    db.flush()

    if attachment_ids:
        attachments = db.execute(
            select(MessageAttachment).where(MessageAttachment.id.in_(attachment_ids))
        ).scalars().all()
        for a in attachments:
            a.message_id = message.id

    conversation.last_message_at = datetime.now(UTC)

    for participant in conversation.participants:
        if participant.id != sender.id:
            notif_service.notify(
                db,
                user_id=participant.id,
                type=NotificationType.MESSAGE_RECEIVED,
                title=f"New message from {sender.first_name}",
                body=(body or "You received a secure message.")[:140],
                link=f"/messages/{conversation.id}",
                data={"conversation_id": conversation.id},
                commit=False,
            )
    return message


def send_message(
    db: Session,
    conversation_id: int,
    sender: User,
    *,
    body: str | None,
    ciphertext: str | None,
    nonce: str | None,
    is_encrypted: bool,
    attachment_ids: list[int] | None,
) -> Message:
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise NotFoundError("Conversation not found.")
    _ensure_participant(db, conversation, sender.id)
    message = _post(
        db,
        conversation,
        sender,
        body=body,
        ciphertext=ciphertext,
        nonce=nonce,
        is_encrypted=is_encrypted,
        attachment_ids=attachment_ids,
    )
    db.commit()
    db.refresh(message)
    return message


def list_conversations(db: Session, user: User) -> list[Conversation]:
    stmt = (
        select(Conversation)
        .join(
            conversation_participants,
            conversation_participants.c.conversation_id == Conversation.id,
        )
        .where(conversation_participants.c.user_id == user.id)
        .order_by(Conversation.last_message_at.desc().nullslast())
    )
    return db.execute(stmt).scalars().unique().all()


def get_conversation(db: Session, conversation_id: int, user: User) -> Conversation:
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise NotFoundError("Conversation not found.")
    _ensure_participant(db, conversation, user.id)
    return conversation


def mark_read(db: Session, conversation_id: int, user: User) -> int:
    conversation = get_conversation(db, conversation_id, user)
    count = 0
    for message in conversation.messages:
        if message.sender_id == user.id:
            continue
        exists = db.execute(
            select(MessageReceipt).where(
                MessageReceipt.message_id == message.id,
                MessageReceipt.user_id == user.id,
            )
        ).scalar_one_or_none()
        if not exists:
            db.add(
                MessageReceipt(
                    message_id=message.id,
                    user_id=user.id,
                    read_at=datetime.now(UTC),
                )
            )
            count += 1
    db.commit()
    return count
