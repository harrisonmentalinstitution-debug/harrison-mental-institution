"""Analytics & reporting endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permissions
from app.core.rbac import Permission
from app.models.user import User
from app.schemas.analytics import DashboardOverview, ReportRequest
from app.services import analytics_service
from app.services.report_service import _styles  # reuse styles helper

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=DashboardOverview)
def overview(
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions(Permission.ANALYTICS_VIEW)),
):
    return analytics_service.dashboard_overview(db)


@router.post("/report")
def generate_report(
    payload: ReportRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions(Permission.REPORT_GENERATE)),
):
    return analytics_service.compute_report(db, payload.report_type)


@router.post("/report.pdf")
def generate_report_pdf(
    payload: ReportRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions(Permission.REPORT_GENERATE)),
):
    import io

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    data = analytics_service.compute_report(db, payload.report_type)
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=20 * mm)
    styles = _styles()
    story = [Paragraph("Harrison Mental Institution", styles["H"]),
             Paragraph(data.get("title", "Report"), styles["Sub"]), Spacer(1, 8 * mm)]

    if data.get("cards"):
        rows = [["Metric", "Value"]] + [[c["label"], f"{c['value']:.0f}"] for c in data["cards"]]
        t = Table(rows, colWidths=[100 * mm, 60 * mm])
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
                               ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b3a67")),
                               ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]))
        story.append(t)
        story.append(Spacer(1, 8 * mm))

    if data.get("series"):
        rows = [["Label", "Value"]] + [[s["label"], f"{s['value']:.2f}"] for s in data["series"]]
        t = Table(rows, colWidths=[100 * mm, 60 * mm])
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
                               ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a936f")),
                               ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]))
        story.append(t)

    doc.build(story)
    return Response(
        content=buf.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{payload.report_type}.pdf"'},
    )
