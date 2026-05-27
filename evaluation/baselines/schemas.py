"""evaluation/baselines/schemas.py — typed Pydantic schemas for baseline management"""
from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field

__version__ = "1.0.0"


class TrendDirection(StrEnum):
    IMPROVING = "improving"
    STABLE = "stable"
    DEGRADING = "degrading"


class BaselineMetadata(BaseModel):
    """Metadata embedded in every baseline snapshot."""
    snapshot_id: str = Field(..., description="e.g. 'v1.0.0-20260527-a1b2c3d4'")
    version: str = Field(..., description="Semver: '1.0.0'")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    git_commit: str = Field(default="", description="Full SHA")
    git_branch: str = Field(default="")
    description: str = Field(default="")
    report_reference: str = Field(default="", description="Reference to benchmark report ID")
    schema_version: str = Field(default="1.0.0")
    predecessor: str | None = Field(default=None, description="Previous snapshot_id for chain")


class BaselineSnapshot(BaseModel):
    """Immutable snapshot of a benchmark result for historical comparison."""
    metadata: BaselineMetadata
    pass_rate: float = Field(ge=0.0, le=1.0)
    aggregate_hallucination_score: float = Field(ge=0.0, le=1.0)
    aggregate_citation_score: float = Field(ge=0.0, le=1.0)
    calibration_ece: float
    calibration_mce: float
    regression_vs_previous: dict | None = Field(default=None, description="Delta from predecessor")
    raw_report_digest: str = Field(default="", description="SHA256 hash of source report file")
    case_details: dict = Field(
        default_factory=dict, description="Per-case scores for fine-grained comparison"
    )


class BaselineIndex(BaseModel):
    """Index of all baselines in storage."""
    __version__: str = "1.0.0"
    snapshots: list[BaselineMetadata] = Field(default_factory=list)
    active_baseline_id: str | None = Field(default=None, description="Currently promoted baseline")
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class DriftMetric(BaseModel):
    """Drift data for a single metric over time."""
    metric_name: str
    values: list[float] = Field(default_factory=list, description="Ordered oldest to newest")
    labels: list[str] = Field(default_factory=list, description="snapshot_id per value")
    mean: float = 0.0
    std_dev: float = 0.0
    slope: float = Field(default=0.0, description="Linear regression slope")
    is_accelerating: bool = False


class DriftReport(BaseModel):
    """Historical drift analysis across multiple baselines."""
    baseline_range: tuple[str, str] = Field(
        default=("", ""), description="(oldest_snapshot_id, newest_snapshot_id)"
    )
    span_count: int = 0
    metrics: dict[str, DriftMetric] = Field(default_factory=dict)
    trends: dict[str, TrendDirection] = Field(default_factory=dict)
    acceleration_points: list[dict] = Field(default_factory=list)
    summary: str = ""


class PromoteResult(BaseModel):
    """Result of promoting a snapshot to active baseline."""
    snapshot_id: str
    previous_active_id: str | None = None
    promoted_at: datetime = Field(default_factory=datetime.utcnow)
    gates_passed: bool = True
    approval_required: bool = True
    message: str = ""
