"""Administrator AI Productivity Suite.

Accessible only to administrators/authorized staff. Boosts productivity across
email generation, report writing, research, content, documents and analytics.
It is NOT used for diagnosing patients.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.ai.client import claude
from app.core.config import settings
from app.models.enums import AIAssistantType
from app.models.system import AIConversation, AIMessage
from app.models.user import User
from app.services import analytics_service

BASE_SYSTEM = """You are the Harrison Mental Institution Administrator Productivity Assistant.
You support administrators and authorized staff with business operations for a mental
health platform. You produce polished, professional, ready-to-use output.

GLOBAL RULES:
- You never diagnose patients or provide individualized clinical treatment advice.
- Maintain a warm, trustworthy, medically-appropriate tone.
- Respect patient confidentiality; never invent private patient data.
- When citing external facts, present them as general best-practice guidance and note
  that clinical/legal decisions require verification with primary sources."""

TOOL_PROMPTS: dict[str, str] = {
    "email": (
        "TASK: Write a professional email. Return a subject line (prefixed 'Subject:') "
        "followed by a well-structured, on-brand email body. Common types: appointment "
        "reminders, follow-ups, newsletters, welcome emails, patient announcements, "
        "internal communications."
    ),
    "report": (
        "TASK: Write a clear business report. Use headings, bullet points and a short "
        "executive summary. Types: business reports, monthly statistics, patient trends, "
        "appointment summaries, staff productivity, revenue summaries, assessment analytics. "
        "Incorporate the provided METRICS data where relevant."
    ),
    "research": (
        "TASK: Act as a research assistant on mental-health best practices, healthcare "
        "regulations, clinical guidelines, industry trends and public-health initiatives. "
        "Summarize findings with clearly-labelled 'Sources:' as general references. Be explicit "
        "that these are informational and require verification with primary sources."
    ),
    "content": (
        "TASK: Generate publishable content: blog articles, educational content, social posts, "
        "website announcements, event promotions or wellness campaigns. Provide an SEO-friendly "
        "title, the content, and 3-6 suggested tags."
    ),
    "document": (
        "TASK: Generate a professional document template: referral letters, internal memos, staff "
        "notices, policy drafts, meeting minutes, consent documents or marketing materials. "
        "Use clear placeholders in [BRACKETS] for details to be filled in."
    ),
    "analytics": (
        "TASK: Answer the administrator's analytics question using the provided METRICS. Provide a "
        "concise narrative insight and, when relevant, describe the trend. Do not fabricate numbers "
        "beyond what METRICS supports."
    ),
}


def _get_or_create_conversation(
    db: Session, user: User, conversation_id: int | None, tool: str
) -> AIConversation:
    if conversation_id:
        convo = db.get(AIConversation, conversation_id)
        if convo:
            return convo
    convo = AIConversation(
        user_id=user.id,
        assistant=AIAssistantType.ADMIN,
        title=f"Admin: {tool}",
    )
    db.add(convo)
    db.flush()
    return convo


def run(
    db: Session,
    user: User,
    *,
    tool: str,
    prompt: str,
    context: dict,
    conversation_id: int | None,
) -> dict:
    tool = tool.lower().strip()
    tool_prompt = TOOL_PROMPTS.get(tool, TOOL_PROMPTS["report"])

    metrics_block = ""
    chart = None
    if tool in ("report", "analytics"):
        report_type = context.get("report_type", "monthly_summary")
        data = analytics_service.compute_report(db, report_type)
        metrics_block = f"\n\nMETRICS ({data.get('title')}):\n{data}"
        if data.get("series"):
            chart = {"type": "bar", "title": data["title"], "series": data["series"]}

    convo = _get_or_create_conversation(db, user, conversation_id, tool)
    db.add(AIMessage(conversation_id=convo.id, role="user", content=prompt, tool_name=tool))
    db.flush()

    system = f"{BASE_SYSTEM}\n\n{tool_prompt}{metrics_block}"
    history = [
        {"role": m.role, "content": m.content}
        for m in convo.messages
        if m.role in ("user", "assistant")
    ]
    output = claude.complete(
        system=system,
        messages=history + [{"role": "user", "content": prompt}],
        model=settings.AI_ADMIN_MODEL,
        temperature=0.5,
        max_tokens=3000,
    )

    citations: list[str] = []
    if "Sources:" in output:
        tail = output.split("Sources:", 1)[1]
        citations = [line.strip("-• ").strip() for line in tail.splitlines() if line.strip()][:8]

    db.add(AIMessage(conversation_id=convo.id, role="assistant", content=output, tool_name=tool))
    db.commit()

    return {
        "conversation_id": convo.id,
        "tool": tool,
        "output": output,
        "citations": citations,
        "chart": chart,
    }
