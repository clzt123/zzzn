from __future__ import annotations

import hashlib
import uuid

from governance.operations_council.schemas import MonthlyOperationalReview, PREFIX


class MonthlyOperationalReviewer:
    """Conducts monthly operational reviews and tracks KPI performance."""

    def __init__(self) -> None:
        self._data: dict = {}

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        review_id = data.get("review_id", f"{PREFIX}-MO-{uuid.uuid4().hex[:8]}")
        month_label = data.get("month_label", "")
        kpis_reviewed = data.get("kpis_reviewed", 0)
        kpi_pass_rate = data.get("kpi_pass_rate", 0.0)
        review_findings = data.get("review_findings", [])

        raw = f"{review_id}:{month_label}:{kpis_reviewed}:{(kpi_pass_rate if kpis_reviewed else 0.0):.4f}"
        monthly_hash = hashlib.sha256(raw.encode()).hexdigest()

        self._data = {
            "review_id": review_id,
            "month_label": month_label,
            "kpis_reviewed": kpis_reviewed,
            "kpi_pass_rate": kpi_pass_rate,
            "review_findings": list(review_findings),
            "monthly_hash": monthly_hash,
        }
        return self._data

    def to_schema(self, result: dict) -> MonthlyOperationalReview:
        return MonthlyOperationalReview(**result)
