"""operations/correlation/schemas — Pydantic v2 schemas for alert correlation"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AlertRecord(BaseModel):
    """A single alert from any platform source."""

    alert_id: str
    source: str
    service: str
    message: str
    timestamp: datetime
    severity: Literal["critical", "high", "medium", "low"] = "medium"
    tags: list[str] = Field(default_factory=list)
    trace_id: str | None = None


class FingerprintResult(BaseModel):
    """Result of alert fingerprinting for deduplication."""

    fingerprint: str
    input_alert_id: str
    similar_alert_ids: list[str] = Field(default_factory=list)
    is_duplicate: bool = False


class AlertCluster(BaseModel):
    """A cluster of related alerts."""

    cluster_id: str
    root_alert: AlertRecord
    related_alerts: list[AlertRecord] = Field(default_factory=list)
    count: int = 1
    fingerprint: str = ""


class TemporalCorrelation(BaseModel):
    """Two or more alerts correlated by time proximity."""

    alert_ids: list[str] = Field(default_factory=list)
    window_start: datetime | None = None
    window_end: datetime | None = None
    co_occurrence_count: int = 0
    significance: float = 0.0


class CrossServiceDependency(BaseModel):
    """Service dependency graph representation."""

    service_name: str
    depends_on: list[str] = Field(default_factory=list)
    depended_on_by: list[str] = Field(default_factory=list)


class RootCauseRanking(BaseModel):
    """Ranked root cause candidates for an incident."""

    candidate_service: str
    score: float = 0.0
    evidence: list[str] = Field(default_factory=list)
    rank: int = 0


class CorrelationReport(BaseModel):
    """Complete alert correlation report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    total_alerts: int = 0
    deduplicated_alerts: int = 0
    clusters: list[AlertCluster] = Field(default_factory=list)
    temporal_correlations: list[TemporalCorrelation] = Field(default_factory=list)
    root_cause_rankings: list[RootCauseRanking] = Field(default_factory=list)
    cascading_failures: list[list[str]] = Field(default_factory=list)
    summary: str = ""
