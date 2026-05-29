"""executive/weekly_summary â?synthesizes weekly executive summaries"""

from __future__ import annotations

from datetime import datetime, timedelta

from operations.executive.schemas import WeeklyExecutiveSummary


class WeeklySummaryGenerator:
    """Generates weekly executive summaries from all data sources."""

    def generate(
        self,
        week_start: str | None = None,
        highlights: list[str] | None = None,
        risks: list[str] | None = None,
        recommendations: list[str] | None = None,
    ) -> WeeklyExecutiveSummary:
        if week_start is None:
            today = datetime.utcnow()
            monday = today - timedelta(days=today.weekday())
            week_start = monday.strftime("%Y-%m-%d")
            week_end = (monday + timedelta(days=6)).strftime("%Y-%m-%d")
        else:
            week_start_dt = datetime.strptime(week_start, "%Y-%m-%d")
            week_end = (week_start_dt + timedelta(days=6)).strftime("%Y-%m-%d")

        all_risks = risks or []

        if not all_risks:
            overall_status = "healthy"
        elif len(all_risks) <= 2:
            overall_status = "warning"
        else:
            overall_status = "critical"

        return WeeklyExecutiveSummary(
            week_start=week_start,
            week_end=week_end,
            overall_status=overall_status,
            key_highlights=highlights or [],
            key_risks=all_risks,
            recommendations=recommendations or [],
        )
