"""Transactional email delivery via SMTP with a safe development fallback."""
from __future__ import annotations

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from jinja2 import Environment, select_autoescape

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("app.email")

_jinja = Environment(autoescape=select_autoescape(["html", "xml"]))

_BASE_TEMPLATE = """\
<!doctype html><html><body style="margin:0;background:#f1f5f9;font-family:Segoe UI,Arial,sans-serif;">
  <div style="max-width:560px;margin:24px auto;background:#fff;border-radius:16px;overflow:hidden;
              box-shadow:0 8px 30px rgba(2,6,23,.08);">
    <div style="background:linear-gradient(135deg,#0b3a67,#1a936f);padding:24px 28px;color:#fff;">
      <h1 style="margin:0;font-size:20px;">Harrison Mental Institution</h1>
    </div>
    <div style="padding:28px;color:#0f172a;line-height:1.6;font-size:15px;">{{ content }}</div>
    <div style="padding:18px 28px;background:#f8fafc;color:#64748b;font-size:12px;">
      You are receiving this because you have an account with Harrison Mental Institution.<br/>
      This message may contain confidential health-related information.
    </div>
  </div></body></html>"""


def render_email(inner_html: str) -> str:
    return _jinja.from_string(_BASE_TEMPLATE).render(content=inner_html)


def send_email(to: str, subject: str, html: str) -> bool:
    """Send an email. In development without SMTP configured, log instead."""
    body = render_email(html)

    if not settings.SMTP_HOST or settings.ENVIRONMENT in ("development", "test"):
        logger.info("EMAIL (dev fallback) -> %s | %s", to, subject)
        logger.debug("EMAIL body:\n%s", body)
        return True

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{settings.EMAILS_FROM_NAME} <{settings.EMAILS_FROM_EMAIL}>"
    msg["To"] = to
    msg.attach(MIMEText(body, "html"))

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
            if settings.SMTP_TLS:
                server.starttls()
            if settings.SMTP_USER:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.EMAILS_FROM_EMAIL, [to], msg.as_string())
        logger.info("Email sent to %s: %s", to, subject)
        return True
    except Exception as exc:  # noqa: BLE001
        logger.error("Failed to send email to %s: %s", to, exc)
        return False


# --- Ready-made messages -------------------------------------------------- #
def send_verification_email(to: str, name: str, token: str) -> None:
    link = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    send_email(
        to,
        "Verify your email address",
        f"<p>Hi {name},</p><p>Welcome to Harrison Mental Institution. "
        f"Please confirm your email address to activate your account.</p>"
        f'<p><a href="{link}" style="display:inline-block;background:#1a936f;color:#fff;'
        f'padding:12px 22px;border-radius:10px;text-decoration:none;">Verify email</a></p>'
        f"<p style='color:#64748b;font-size:13px;'>Or paste this link: {link}</p>",
    )


def send_password_reset_email(to: str, name: str, token: str) -> None:
    link = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    send_email(
        to,
        "Reset your password",
        f"<p>Hi {name},</p><p>We received a request to reset your password. "
        f"This link expires in {settings.PASSWORD_RESET_EXPIRE_HOURS} hours.</p>"
        f'<p><a href="{link}" style="display:inline-block;background:#0b3a67;color:#fff;'
        f'padding:12px 22px;border-radius:10px;text-decoration:none;">Reset password</a></p>'
        f"<p style='color:#64748b;font-size:13px;'>If you did not request this, you can ignore this email.</p>",
    )


def send_assessment_ready_email(to: str, name: str, template_title: str) -> None:
    link = f"{settings.FRONTEND_URL}/dashboard/assessments"
    send_email(
        to,
        "Your assessment report is ready",
        f"<p>Hi {name},</p><p>A licensed reviewer has completed the review of your "
        f"<strong>{template_title}</strong> screening. Your report is now available.</p>"
        f'<p><a href="{link}" style="display:inline-block;background:#1a936f;color:#fff;'
        f'padding:12px 22px;border-radius:10px;text-decoration:none;">View report</a></p>'
        f"<p style='color:#64748b;font-size:13px;'>Remember: screening tools are not a "
        f"medical diagnosis. Please consult a licensed professional for diagnosis and treatment.</p>",
    )


def send_appointment_confirmation(to: str, name: str, when: str) -> None:
    send_email(
        to,
        "Your appointment is confirmed",
        f"<p>Hi {name},</p><p>Your appointment is confirmed for <strong>{when}</strong>.</p>"
        f"<p>We look forward to supporting you.</p>",
    )
