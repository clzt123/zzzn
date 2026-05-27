from __future__ import annotations

import threading
from typing import Optional

from governance.operations_council.schemas import (
    PREFIX,
    AIChangeReview,
    ConstitutionalOverride,
    CouncilDecision,
    ExecutiveReviewSchedule,
    GovernanceDriftReview,
    IncidentAdjudication,
    MonthlyOperationalReview,
    OperationsCouncilReport,
)
from governance.operations_council.change_review import AIChangeReviewBoard
from governance.operations_council.monthly_review import MonthlyOperationalReviewer
from governance.operations_council.drift_review import GovernanceDriftReviewer
from governance.operations_council.incident_adjudication import IncidentAdjudicationEngine
from governance.operations_council.constitutional_override import ConstitutionalOverrideTracker
from governance.operations_council.council_decision import CouncilDecisionRecorder
from governance.operations_council.review_scheduler import ExecutiveReviewScheduler


class OperationsCouncilEngine:
    """Singleton engine that orchestrates all governance operations council components."""

    _instance: Optional[OperationsCouncilEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        if OperationsCouncilEngine._instance is not None:
            return
        self._change_review = AIChangeReviewBoard()
        self._monthly_review = MonthlyOperationalReviewer()
        self._drift_review = GovernanceDriftReviewer()
        self._incident_adjudication = IncidentAdjudicationEngine()
        self._constitutional_override = ConstitutionalOverrideTracker()
        self._council_decision = CouncilDecisionRecorder()
        self._review_scheduler = ExecutiveReviewScheduler()

    @classmethod
    def get_instance(cls) -> OperationsCouncilEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> OperationsCouncilReport:
        data = data or {}

        cr_data = data.get("ai_change_review", None)
        cr_result = self._change_review.run(cr_data)
        cr_schema = self._change_review.to_schema(cr_result)

        mo_data = data.get("monthly_operational_review", None)
        mo_result = self._monthly_review.run(mo_data)
        mo_schema = self._monthly_review.to_schema(mo_result)

        gd_data = data.get("governance_drift_review", None)
        gd_result = self._drift_review.run(gd_data)
        gd_schema = self._drift_review.to_schema(gd_result)

        ia_data = data.get("incident_adjudication", None)
        ia_result = self._incident_adjudication.run(ia_data)
        ia_schema = self._incident_adjudication.to_schema(ia_result)

        co_data = data.get("constitutional_override", None)
        co_result = self._constitutional_override.run(co_data)
        co_schema = self._constitutional_override.to_schema(co_result)

        cd_data = data.get("council_decision", None)
        cd_result = self._council_decision.run(cd_data)
        cd_schema = self._council_decision.to_schema(cd_result)

        er_data = data.get("executive_review_schedule", None)
        er_result = self._review_scheduler.run(er_data)
        er_schema = self._review_scheduler.to_schema(er_result)

        scores: list[float] = []
        scores.append(cr_schema.review_completeness)
        scores.append(mo_schema.kpi_pass_rate)
        if gd_schema.drift_detected:
            scores.append(round(1.0 - gd_schema.drift_magnitude, 4))
        else:
            scores.append(1.0)
        scores.append(ia_schema.adjudication_accuracy)
        scores.append(er_schema.compliance_score)

        overall_council_score = round(sum(scores) / len(scores), 4)

        summary_parts: list[str] = []
        summary_parts.append(f"AI Change Review: {cr_schema.review_completeness:.2f}")
        summary_parts.append(f"Monthly KPI Pass Rate: {mo_schema.kpi_pass_rate:.2f}")
        summary_parts.append(f"Drift Magnitude: {gd_schema.drift_magnitude:.2f}")
        summary_parts.append(f"Adjudication Accuracy: {ia_schema.adjudication_accuracy:.2f}")
        summary_parts.append(f"Compliance Score: {er_schema.compliance_score:.2f}")
        summary = " | ".join(summary_parts)

        return OperationsCouncilReport(
            ai_change_review=cr_schema,
            monthly_operational_review=mo_schema,
            governance_drift_review=gd_schema,
            incident_adjudication=ia_schema,
            constitutional_override=co_schema,
            council_decision=cd_schema,
            executive_review_schedule=er_schema,
            overall_council_score=overall_council_score,
            summary=summary,
        )
