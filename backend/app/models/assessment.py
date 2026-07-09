"""Mental-health assessment engine models and the mandatory review workflow."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import AssessmentStatus, ReviewDecision, SeverityBand


class AssessmentTemplate(Base):
    """A screening questionnaire definition (e.g. Depression Screening)."""

    __tablename__ = "assessment_templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(160))
    subtitle: Mapped[str] = mapped_column(String(255), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String(80), default="general")
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=8)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Scoring configuration:
    # scale maps a response value (1..5) to points; reverse_scored questions invert.
    max_score: Mapped[float] = mapped_column(Float, default=0.0)
    # Severity bands: list of {min, max, band, label, guidance}
    scoring_bands: Mapped[list] = mapped_column(JSON, default=list)

    disclaimer: Mapped[str] = mapped_column(
        Text,
        default=(
            "This assessment is an educational screening tool and is not a medical "
            "diagnosis. Please consult a licensed mental health professional for "
            "diagnosis and treatment."
        ),
    )

    questions: Mapped[list[AssessmentQuestion]] = relationship(
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="AssessmentQuestion.order",
        lazy="selectin",
    )
    submissions: Mapped[list[AssessmentSubmission]] = relationship(
        back_populates="template"
    )


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"
    __table_args__ = (
        UniqueConstraint("template_id", "order", name="uq_template_question_order"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_id: Mapped[int] = mapped_column(
        ForeignKey("assessment_templates.id", ondelete="CASCADE"), index=True
    )
    order: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    # Optional sub-scale grouping (e.g. "sleep", "mood")
    dimension: Mapped[str | None] = mapped_column(String(80), nullable=True)
    reverse_scored: Mapped[bool] = mapped_column(Boolean, default=False)
    weight: Mapped[float] = mapped_column(Float, default=1.0)

    template: Mapped[AssessmentTemplate] = relationship(back_populates="questions")


class AssessmentSubmission(Base):
    """A patient's attempt at an assessment plus its review lifecycle."""

    __tablename__ = "assessment_submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_id: Mapped[int] = mapped_column(
        ForeignKey("assessment_templates.id", ondelete="RESTRICT"), index=True
    )
    patient_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    status: Mapped[AssessmentStatus] = mapped_column(
        Enum(AssessmentStatus), default=AssessmentStatus.IN_PROGRESS, index=True
    )

    # answers auto-saved as {question_id: value(1..5)}
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    progress: Mapped[int] = mapped_column(Integer, default=0)  # 0..100

    # Internal (not shown to patient until approved)
    raw_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    normalized_score: Mapped[float | None] = mapped_column(Float, nullable=True)  # 0..100
    severity: Mapped[SeverityBand | None] = mapped_column(Enum(SeverityBand), nullable=True)
    dimension_scores: Mapped[dict] = mapped_column(JSON, default=dict)
    priority_flag: Mapped[bool] = mapped_column(Boolean, default=False)  # e.g. severe band

    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    reviewer_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    # The professional summary released to the patient after approval:
    released_report: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommend_appointment: Mapped[bool] = mapped_column(Boolean, default=False)

    template: Mapped[AssessmentTemplate] = relationship(back_populates="submissions")
    reviews: Mapped[list[AssessmentReview]] = relationship(
        back_populates="submission",
        cascade="all, delete-orphan",
        order_by="AssessmentReview.created_at",
    )


class AssessmentReview(Base):
    """An action taken by a reviewer on a submission (full audit trail)."""

    __tablename__ = "assessment_reviews"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    submission_id: Mapped[int] = mapped_column(
        ForeignKey("assessment_submissions.id", ondelete="CASCADE"), index=True
    )
    reviewer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    decision: Mapped[ReviewDecision] = mapped_column(Enum(ReviewDecision))
    # Comment visible to patient when the decision releases the report
    patient_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Internal-only professional comment
    internal_note: Mapped[str | None] = mapped_column(Text, nullable=True)

    submission: Mapped[AssessmentSubmission] = relationship(back_populates="reviews")
