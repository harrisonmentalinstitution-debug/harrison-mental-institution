"""Anthropic Claude client wrapper with a deterministic offline fallback.

The wrapper keeps the rest of the codebase decoupled from the SDK and lets the
platform run end-to-end in development/CI without an API key (it returns a
structured, safe fallback response instead of failing).
"""
from __future__ import annotations

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("app.ai")


class ClaudeClient:
    def __init__(self) -> None:
        self._client = None
        self.enabled = bool(settings.ANTHROPIC_API_KEY)
        if self.enabled:
            try:
                import anthropic

                self._client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            except Exception as exc:  # noqa: BLE001
                logger.error("Failed to initialise Anthropic client: %s", exc)
                self.enabled = False

    def complete(
        self,
        *,
        system: str,
        messages: list[dict],
        model: str | None = None,
        max_tokens: int | None = None,
        temperature: float = 0.4,
    ) -> str:
        model = model or settings.AI_MODEL
        max_tokens = max_tokens or settings.AI_MAX_TOKENS

        if not self.enabled or not self._client:
            return self._fallback(system, messages)

        try:
            resp = self._client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system,
                messages=[{"role": m["role"], "content": m["content"]} for m in messages],
            )
            return "".join(
                block.text for block in resp.content if getattr(block, "type", "") == "text"
            ).strip()
        except Exception as exc:  # noqa: BLE001
            logger.error("Claude completion failed: %s", exc)
            return self._fallback(system, messages)

    @staticmethod
    def _fallback(system: str, messages: list[dict]) -> str:
        last_user = next(
            (m["content"] for m in reversed(messages) if m["role"] == "user"), ""
        )
        return (
            "Thanks for your message. Our AI assistant is running in offline mode "
            "right now, so here is a helpful general response.\n\n"
            f"Regarding: \"{last_user[:180]}\"\n\n"
            "• You can book an appointment from the Book Appointment page.\n"
            "• Mental health screenings are available in the Assessment Center; results "
            "are released after review by a licensed member of our team.\n"
            "• For urgent help, please use the Emergency Help page or contact local "
            "emergency services.\n\n"
            "If you'd like, I can connect you with a human support agent."
        )


claude = ClaudeClient()
