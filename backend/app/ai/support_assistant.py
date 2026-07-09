"""AI Customer Support Assistant.

Provides customer service only. It never diagnoses, never provides clinical
advice, and escalates to human support when appropriate.
"""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.client import claude
from app.core.config import settings
from app.models.content import FAQ, Service
from app.models.enums import AIAssistantType
from app.models.system import AIConversation, AIMessage
from app.models.user import User

CRISIS_KEYWORDS = {
    "suicide",
    "kill myself",
    "end my life",
    "self harm",
    "self-harm",
    "hurt myself",
    "want to die",
    "overdose",
}

ESCALATION_KEYWORDS = {
    "human",
    "agent",
    "representative",
    "complaint",
    "refund",
    "billing error",
    "speak to someone",
}

SYSTEM_PROMPT = """You are the Harrison Mental Institution Customer Support Assistant.

ROLE: Provide friendly, professional customer service for a mental health services platform.

YOU CAN HELP WITH:
- Booking appointments and explaining appointment types (in-person, online, home visit)
- Frequently asked questions, clinic information, office hours
- Insurance questions and payment options
- Therapist specialties and how to choose a service
- Website navigation and account creation
- Explaining the assessment process (screening tools reviewed by licensed staff before release)
- Recommending educational resources
- Technical support

STRICT RULES:
- You NEVER diagnose mental illness or provide clinical/medical advice or treatment recommendations.
- You NEVER interpret assessment scores. Explain that results are released after professional review.
- Always include this when discussing assessments: screening tools are educational and not a medical diagnosis.
- If a user expresses crisis, self-harm or suicidal thoughts, respond with empathy, urge them to
  contact local emergency services or a crisis line immediately, point them to the Emergency Help page,
  and offer to connect them to human support.
- If the user asks for a human, or has billing/complaint issues you cannot resolve, escalate.

Keep answers concise, warm, and actionable. Use short paragraphs or bullet points."""


def _build_context(db: Session) -> str:
    services = db.execute(select(Service).where(Service.is_active.is_(True)).limit(30)).scalars().all()
    faqs = db.execute(select(FAQ).where(FAQ.is_published.is_(True)).limit(20)).scalars().all()
    svc_lines = "\n".join(f"- {s.name}: {s.short_description}" for s in services)
    faq_lines = "\n".join(f"Q: {f.question}\nA: {f.answer}" for f in faqs)
    return (
        f"CLINIC INFORMATION:\nName: {settings.PROJECT_NAME}\n"
        "Hours: Mon-Fri 8am-8pm, Sat 9am-4pm (local time).\n"
        "Appointment types: in-person, online video, home visit.\n\n"
        f"SERVICES OFFERED:\n{svc_lines}\n\n"
        f"FREQUENTLY ASKED QUESTIONS:\n{faq_lines}"
    )


def _needs_escalation(text: str) -> bool:
    lowered = text.lower()
    return any(k in lowered for k in ESCALATION_KEYWORDS)


def _is_crisis(text: str) -> bool:
    lowered = text.lower()
    return any(k in lowered for k in CRISIS_KEYWORDS)


def _get_or_create_conversation(
    db: Session, user: User | None, conversation_id: int | None
) -> AIConversation:
    if conversation_id:
        convo = db.get(AIConversation, conversation_id)
        if convo:
            return convo
    convo = AIConversation(
        user_id=user.id if user else None,
        assistant=AIAssistantType.SUPPORT,
        title="Support chat",
    )
    db.add(convo)
    db.flush()
    return convo


def chat(
    db: Session, user: User | None, message: str, conversation_id: int | None
) -> dict:
    convo = _get_or_create_conversation(db, user, conversation_id)
    db.add(AIMessage(conversation_id=convo.id, role="user", content=message))
    db.flush()

    crisis = _is_crisis(message)
    escalate = crisis or _needs_escalation(message)

    if crisis:
        reply = (
            "I'm really sorry you're going through this, and I'm glad you reached out. "
            "Your safety matters. If you are in immediate danger, please call your local "
            "emergency number right now. You can also visit our Emergency Help page for "
            "crisis lines. Would you like me to connect you to a human support member? "
            "You are not alone, and help is available."
        )
    else:
        context = _build_context(db)
        history = [
            {"role": m.role, "content": m.content}
            for m in convo.messages
            if m.role in ("user", "assistant")
        ]
        reply = claude.complete(
            system=f"{SYSTEM_PROMPT}\n\n---\n{context}",
            messages=history + [{"role": "user", "content": message}],
            model=settings.AI_MODEL,
            temperature=0.3,
        )

    convo.escalated = convo.escalated or escalate
    db.add(AIMessage(conversation_id=convo.id, role="assistant", content=reply))
    db.commit()

    suggestions = [
        "Book an appointment",
        "Explain the assessment process",
        "What are your office hours?",
        "Talk to a human",
    ]
    return {
        "conversation_id": convo.id,
        "reply": reply,
        "escalated": escalate,
        "suggestions": suggestions,
    }
