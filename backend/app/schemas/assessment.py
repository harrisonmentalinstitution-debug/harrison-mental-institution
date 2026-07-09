"""Assessment engine & review-workflow schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import AssessmentStatus, ReviewDecision, SeverityBand
from app.schemas.common import ORMModel

RESPONSE_LABELS = {
    1: "Strongly Disagree",
    2: "Disagree",
    3: "Neutral",
    4: "Agree",
    5: "Strongly Agree",
}


class QuestionOut(ORMModel):
    id: int
    order: int
    text: str
    dimension: str | None = None


class TemplateSummary(ORMModel):
    id: int
    slug: str
    title: str
    subtitle: str
    description: str
    category: str
    estimated_minutes: int
    is_active: bool
    question_count: int = 0


class TemplateDetail(TemplateSummary):
    disclaimer: str
    questions: list[QuestionOut] = []


class StartSubmissionRequest(BaseModel):
    template_slug: str


class SaveProgressRequest(BaseModel):
    answers: dict[int, int] = Field(
        description="Map of question_id -> response value (1..5)."
    )


class SubmitRequest(BaseModel):
    answers: dict[int, int]


class ReviewOut(ORMModel):
    id: int
    reviewer_id: int | None
    decision: ReviewDecision
    patient_note: str | None
    internal_note: str | None
    created_at: datetime


class SubmissionOut(ORMModel):
    id: int
    template_id: int
    patient_id: int
    status: AssessmentStatus
    progress: int
    answers: dict
    submitted_at: datetime | None
    reviewed_at: datetime | None
    released_at: datetime | None
    created_at: datetime


class PatientSubmissionOut(ORMModel):
    """Patient-facing view — hides internal scores until approved."""

    id: int
    template_id: int
    status: AssessmentStatus
    progress: int
    submitted_at: datetime | None
    released_at: datetime | None
    released_report: str | None = None
    recommend_appointment: bool = False
    disclaimer: str = (
        "This assessment is an educational screening tool and is not a medical "
        "diagnosis. Please consult a licensed mental health professional for "
        "diagnosis and treatment."
    )


class ReviewerSubmissionOut(SubmissionOut):
    """Reviewer-facing view — includes internal scores."""

    raw_score: float | None = None
    normalized_score: float | None = None
    severity: SeverityBand | None = None
    dimension_scores: dict = {}
    priority_flag: bool = False
    reviewer_id: int | None = None
    reviews: list[ReviewOut] = []


class ReviewActionRequest(BaseModel):
    decision: ReviewDecision
    patient_note: str | None = None
    internal_note: str | None = None
    released_report: str | None = None
    recommend_appointment: bool = False


class ReviewQueueFilters(BaseModel):
    status: AssessmentStatus | None = None
    priority_only: bool = False
    template_slug: str | None = None
    search: str | None = None
