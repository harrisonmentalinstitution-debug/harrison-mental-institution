from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.models.appointment import TherapistProfile
from tests.conftest import auth_headers


def test_public_services_and_faqs(client, seeded):
    services = client.get("/api/v1/services")
    assert services.status_code == 200
    assert len(services.json()) >= 20  # all 21 service pages

    faqs = client.get("/api/v1/faqs")
    assert faqs.status_code == 200
    assert len(faqs.json()) > 0


def test_book_appointment(client, seeded, db):
    therapist_profile = db.execute(select(TherapistProfile)).scalars().first()
    therapist_user_id = therapist_profile.user_id

    patient = auth_headers(client, "patient@harrison.health", "Passw0rd!User")
    # next Monday 10:00 UTC
    now = datetime.now(timezone.utc)
    days_ahead = (7 - now.weekday()) % 7 or 7
    start = (now + timedelta(days=days_ahead)).replace(hour=10, minute=0, second=0, microsecond=0)

    resp = client.post(
        "/api/v1/appointments",
        json={
            "therapist_id": therapist_user_id,
            "appointment_type": "online",
            "scheduled_start": start.isoformat(),
            "duration_minutes": 60,
            "reason": "Initial consultation",
        },
        headers=patient,
    )
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["status"] in ("requested", "waitlisted")
    assert body["video_room_url"] is not None


def test_ai_support_chat_offline(client, seeded):
    resp = client.post(
        "/api/v1/ai/support/chat",
        json={"message": "What are your office hours?"},
    )
    assert resp.status_code == 200
    assert "reply" in resp.json()


def test_ai_support_escalates_on_crisis(client, seeded):
    resp = client.post(
        "/api/v1/ai/support/chat",
        json={"message": "I want to hurt myself"},
    )
    assert resp.status_code == 200
    assert resp.json()["escalated"] is True
