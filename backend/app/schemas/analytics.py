"""Analytics & reporting schemas."""
from __future__ import annotations

from pydantic import BaseModel


class MetricCard(BaseModel):
    label: str
    value: float
    delta_pct: float | None = None
    unit: str = ""


class SeriesPoint(BaseModel):
    label: str
    value: float


class ChartSeries(BaseModel):
    name: str
    points: list[SeriesPoint]


class DashboardOverview(BaseModel):
    cards: list[MetricCard]
    appointments_trend: list[SeriesPoint]
    assessments_by_type: list[SeriesPoint]
    revenue_trend: list[SeriesPoint]
    service_popularity: list[SeriesPoint]
    therapist_utilization: list[SeriesPoint]


class ReportRequest(BaseModel):
    report_type: str  # monthly_summary | assessment_analytics | revenue | staff_productivity
    start_date: str | None = None
    end_date: str | None = None
