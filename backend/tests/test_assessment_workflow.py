"""End-to-end test of the mandatory assessment review workflow."""
from tests.conftest import auth_headers


def _all_answers(client, slug):
    tpl = client.get(f"/api/v1/assessments/templates/{slug}").json()
    return {str(q["id"]): 4 for q in tpl["questions"]}


def test_full_review_workflow(client, seeded):
    patient = auth_headers(client, "patient@harrison.health", "Passw0rd!User")

    # Start a submission
    start = client.post(
        "/api/v1/assessments/submissions/start",
        json={"template_slug": "depression-screening"},
        headers=patient,
    )
    assert start.status_code == 201, start.text
    submission_id = start.json()["id"]

    # Submit answers
    answers = _all_answers(client, "depression-screening")
    submit = client.post(
        f"/api/v1/assessments/submissions/{submission_id}/submit",
        json={"answers": answers},
        headers=patient,
    )
    assert submit.status_code == 200, submit.text
    # Report must NOT be released to patient yet
    assert submit.json()["status"] == "submitted"
    assert submit.json()["released_report"] is None

    # Patient cannot download the report before approval
    early = client.get(
        f"/api/v1/assessments/submissions/{submission_id}/report.pdf", headers=patient
    )
    assert early.status_code == 403

    # Reviewer (therapist) sees it in the queue
    reviewer = auth_headers(client, "therapist@harrison.health", "Passw0rd!User")
    queue = client.get("/api/v1/assessments/review/queue", headers=reviewer)
    assert queue.status_code == 200
    assert any(item["id"] == submission_id for item in queue.json()["items"])

    # Reviewer approves
    action = client.post(
        f"/api/v1/assessments/review/{submission_id}/action",
        json={
            "decision": "approve",
            "patient_note": "Thank you for completing this screening.",
            "recommend_appointment": True,
        },
        headers=reviewer,
    )
    assert action.status_code == 200, action.text
    assert action.json()["status"] == "approved"

    # Now the patient can see the released report
    mine = client.get(
        f"/api/v1/assessments/submissions/{submission_id}", headers=patient
    ).json()
    assert mine["status"] == "approved"
    assert mine["released_report"] is not None
    assert "not a medical diagnosis" in mine["disclaimer"].lower()

    # And download the PDF
    pdf = client.get(
        f"/api/v1/assessments/submissions/{submission_id}/report.pdf", headers=patient
    )
    assert pdf.status_code == 200
    assert pdf.headers["content-type"] == "application/pdf"


def test_patient_cannot_review(client, seeded):
    patient = auth_headers(client, "patient@harrison.health", "Passw0rd!User")
    assert client.get("/api/v1/assessments/review/queue", headers=patient).status_code == 403
