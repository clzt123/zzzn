from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


PREFIX: str = "GOC"


class AIChangeReview(BaseModel):
    __version__: str = "1.0.0"

    review_id: str = Field(default_factory=lambda: f"{PREFIX}-CR-{uuid.uuid4().hex[:8]}")
    changes_reviewed: int = Field(default=0, ge=0)
    changes_approved: int = Field(default=0, ge=0)
    changes_rejected: int = Field(default=0, ge=0)
    review_decisions: list[str] = Field(default_factory=list)
    review_hash: str = Field(default="")
    review_completeness: float = Field(default=0.0, ge=0, le=1)


class MonthlyOperationalReview(BaseModel):
    __version__: str = "1.0.0"

    review_id: str = Field(default_factory=lambda: f"{PREFIX}-MO-{uuid.uuid4().hex[:8]}")
    month_label: str = Field(default="")
    kpis_reviewed: int = Field(default=0, ge=0)
    kpi_pass_rate: float = Field(default=0.0, ge=0, le=1)
    review_findings: list[str] = Field(default_factory=list)
    monthly_hash: str = Field(default="")


class GovernanceDriftReview(BaseModel):
    __version__: str = "1.0.0"

    drift_id: str = Field(default_factory=lambda: f"{PREFIX}-GD-{uuid.uuid4().hex[:8]}")
    drift_detected: bool = Field(default=False)
    drift_magnitude: float = Field(default=0.0, ge=0, le=1)
    policy_deviations: int = Field(default=0, ge=0)
    drift_evidence: list[str] = Field(default_factory=list)
    drift_hash: str = Field(default="")


class IncidentAdjudication(BaseModel):
    __version__: str = "1.0.0"

    adjudication_id: str = Field(default_factory=lambda: f"{PREFIX}-IA-{uuid.uuid4().hex[:8]}")
    incidents_adjudicated: int = Field(default=0, ge=0)
    adjudication_accuracy: float = Field(default=0.0, ge=0, le=1)
    adjudication_rulings: list[str] = Field(default_factory=list)
    ruling_hash: str = Field(default="")
    appeals_filed: int = Field(default=0, ge=0)


class ConstitutionalOverride(BaseModel):
    __version__: str = "1.0.0"

    override_id: str = Field(default_factory=lambda: f"{PREFIX}-CO-{uuid.uuid4().hex[:8]}")
    overrides_requested: int = Field(default=0, ge=0)
    overrides_granted: int = Field(default=0, ge=0)
    override_rationale: list[str] = Field(default_factory=list)
    override_hash: str = Field(default="")
    executive_signoff: bool = Field(default=False)


class CouncilDecision(BaseModel):
    __version__: str = "1.0.0"

    decision_id: str = Field(default_factory=lambda: f"{PREFIX}-CD-{uuid.uuid4().hex[:8]}")
    decisions_made: int = Field(default=0, ge=0)
    unanimous_decisions: int = Field(default=0, ge=0)
    dissenting_opinions: int = Field(default=0, ge=0)
    decision_hash: str = Field(default="")
    immutable_record: bool = Field(default=True)


class ExecutiveReviewSchedule(BaseModel):
    __version__: str = "1.0.0"

    schedule_id: str = Field(default_factory=lambda: f"{PREFIX}-ER-{uuid.uuid4().hex[:8]}")
    scheduled_reviews: int = Field(default=0, ge=0)
    reviews_completed: int = Field(default=0, ge=0)
    upcoming_deadlines: list[str] = Field(default_factory=list)
    schedule_hash: str = Field(default="")
    compliance_score: float = Field(default=0.0, ge=0, le=1)


class OperationsCouncilReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = Field(
        default_factory=lambda: f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    ai_change_review: Optional[AIChangeReview] = None
    monthly_operational_review: Optional[MonthlyOperationalReview] = None
    governance_drift_review: Optional[GovernanceDriftReview] = None
    incident_adjudication: Optional[IncidentAdjudication] = None
    constitutional_override: Optional[ConstitutionalOverride] = None
    council_decision: Optional[CouncilDecision] = None
    executive_review_schedule: Optional[ExecutiveReviewSchedule] = None
    overall_council_score: float = Field(default=0.0, ge=0, le=1)
    summary: str = Field(default="")
