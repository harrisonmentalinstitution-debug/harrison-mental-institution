"""PDF report generation using ReportLab."""
from __future__ import annotations

import io
from datetime import UTC, datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.models.assessment import AssessmentSubmission
from app.models.user import User

BRAND_BLUE = colors.HexColor("#0b3a67")
BRAND_GREEN = colors.HexColor("#1a936f")

DISCLAIMER = (
    "This assessment is an educational screening tool and is not a medical diagnosis. "
    "Please consult a licensed mental health professional for diagnosis and treatment."
)


def _styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("H", parent=styles["Heading1"], textColor=BRAND_BLUE, fontSize=20))
    styles.add(ParagraphStyle("Sub", parent=styles["Normal"], textColor=BRAND_GREEN, fontSize=12))
    styles.add(
        ParagraphStyle(
            "Disc",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#475569"),
            backColor=colors.HexColor("#f1f5f9"),
            borderPadding=6,
        )
    )
    return styles


def assessment_report_pdf(submission: AssessmentSubmission, patient: User) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=20 * mm, bottomMargin=20 * mm)
    styles = _styles()
    story = []

    story.append(Paragraph("Harrison Mental Institution", styles["H"]))
    story.append(Paragraph("Screening Report", styles["Sub"]))
    story.append(Spacer(1, 8 * mm))

    band = submission.severity.value.replace("_", " ").title() if submission.severity else "N/A"
    meta = [
        ["Patient", patient.full_name],
        ["Assessment", submission.template.title],
        ["Date submitted", submission.submitted_at.strftime("%b %d, %Y") if submission.submitted_at else "-"],
        ["Reviewed", submission.reviewed_at.strftime("%b %d, %Y") if submission.reviewed_at else "-"],
        ["Indicative range", band],
        ["Screening score", f"{submission.normalized_score:.0f}/100" if submission.normalized_score is not None else "-"],
    ]
    table = Table(meta, colWidths=[45 * mm, 110 * mm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef2ff")),
                ("TEXTCOLOR", (0, 0), (0, -1), BRAND_BLUE),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 8 * mm))

    story.append(Paragraph("Reviewer summary", styles["Sub"]))
    story.append(Spacer(1, 3 * mm))
    report_text = (submission.released_report or "Report pending release.").replace("\n", "<br/>")
    story.append(Paragraph(report_text, styles["Normal"]))
    story.append(Spacer(1, 8 * mm))

    if submission.dimension_scores:
        story.append(Paragraph("Sub-scale indicators", styles["Sub"]))
        rows = [["Dimension", "Average (1-5)"]] + [
            [k.title(), f"{v:.1f}"] for k, v in submission.dimension_scores.items()
        ]
        dt = Table(rows, colWidths=[80 * mm, 40 * mm])
        dt.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), BRAND_GREEN),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(dt)
        story.append(Spacer(1, 8 * mm))

    story.append(Paragraph(DISCLAIMER, styles["Disc"]))
    story.append(Spacer(1, 6 * mm))
    story.append(
        Paragraph(
            f"Generated {datetime.now(UTC):%b %d, %Y %H:%M} UTC · Confidential",
            ParagraphStyle("f", fontSize=8, textColor=colors.grey),
        )
    )

    doc.build(story)
    return buf.getvalue()
