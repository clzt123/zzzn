from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

PREFIX: str = "PFI"


def _gen_id(prefix: str) -> str:
    return f"{PREFIX}-{prefix}-{uuid.uuid4().hex[:8]}"


def _gen_report_id() -> str:
    return f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


def _sha256(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


class ShadowModeRCA(BaseModel):
    __version__: str = "1.0.0"

    rca_id: str = Field(default_factory=lambda: _gen_id("SR"))
    shadow_rca_count: int = Field(default=0, ge=0)
    rca_accuracy: float = Field(default=0.0, ge=0, le=1)
    production_impact: float = Field(default=0.0, ge=0, le=1)
    rca_patterns: list[str] = Field(default_factory=list)
    shadow_hash: str = ""


class OperatorTrustMetrics(BaseModel):
    __version__: str = "1.0.0"

    trust_id: str = Field(default_factory=lambda: _gen_id("OT"))
    trust_score: float = Field(default=0.0, ge=0, le=1)
    intervention_acceptance: float = Field(default=0.0, ge=0, le=1)
    false_override_rate: float = Field(default=0.0, ge=0, le=1)
    trust_timeline: list[str] = Field(default_factory=list)
    trust_hash: str = ""


class MTTRImprovement(BaseModel):
    __version__: str = "1.0.0"

    mttr_id: str = Field(default_factory=lambda: _gen_id("MT"))
    mttr_before_ms: float = Field(default=0.0, ge=0)
    mttr_after_ms: float = Field(default=0.0, ge=0)
    improvement_pct: float = Field(default=0.0, ge=0, le=1)
    incident_categories: list[str] = Field(default_factory=list)
    evidence_hash: str = ""


class ScrapReductionTracking(BaseModel):
    __version__: str = "1.0.0"

    tracking_id: str = Field(default_factory=lambda: _gen_id("SC"))
    scrap_rate_before: float = Field(default=0.0, ge=0, le=1)
    scrap_rate_after: float = Field(default=0.0, ge=0, le=1)
    reduction_pct: float = Field(default=0.0, ge=0, le=1)
    scrap_categories: list[str] = Field(default_factory=list)
    tenant_id: str = "default"


class HallucinationRate(BaseModel):
    __version__: str = "1.0.0"

    rate_id: str = Field(default_factory=lambda: _gen_id("HL"))
    hallucination_count: int = Field(default=0, ge=0)
    total_recommendations: int = Field(default=0, ge=0)
    hallucination_rate: float = Field(default=0.0, ge=0, le=1)
    hallucination_types: list[str] = Field(default_factory=list)
    severity_distribution: str = ""


class FalsePositiveRate(BaseModel):
    __version__: str = "1.0.0"

    fp_id: str = Field(default_factory=lambda: _gen_id("FP"))
    false_positives: int = Field(default=0, ge=0)
    true_positives: int = Field(default=0, ge=0)
    false_positive_rate: float = Field(default=0.0, ge=0, le=1)
    rate_trend: list[str] = Field(default_factory=list)
    threshold_adjusted: bool = False


class MESDataIngestion(BaseModel):
    __version__: str = "1.0.0"

    ingestion_id: str = Field(default_factory=lambda: _gen_id("ME"))
    mes_streams: int = Field(default=0, ge=0)
    ingestion_rate: float = Field(default=0.0, ge=0)
    data_freshness_ms: float = Field(default=0.0, ge=0)
    mes_sources: list[str] = Field(default_factory=list)
    ingestion_hash: str = ""


class FactoryPilotReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = Field(default_factory=_gen_report_id)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    shadow_mode_rca: Optional[ShadowModeRCA] = None
    operator_trust_metrics: Optional[OperatorTrustMetrics] = None
    mttr_improvement: Optional[MTTRImprovement] = None
    scrap_reduction_tracking: Optional[ScrapReductionTracking] = None
    hallucination_rate: Optional[HallucinationRate] = None
    false_positive_rate: Optional[FalsePositiveRate] = None
    mes_data_ingestion: Optional[MESDataIngestion] = None
    overall_pilot_score: float = Field(default=0.0, ge=0, le=1)
    summary: str = ""
