"""evaluation/drift/schemas — Pydantic v2 schemas for adaptive drift detection"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from evaluation.baselines.schemas import DriftMetric


class RollingWindowConfig(BaseModel):
    """Configuration for rolling window analysis."""

    window_size_hours: int = 24
    stride_hours: int = 1
    min_data_points: int = 5


class AnomalyScore(BaseModel):
    """Combined Z-score and IQR anomaly detection result."""

    z_score: float = 0.0
    iqr_score: float = 0.0
    is_anomaly: bool = False
    method: str = "z_score"


class EmbeddingDriftResult(BaseModel):
    """Result of embedding drift detection via cosine similarity."""

    detector: str = "embedding"
    cosine_similarities: dict[str, float] = Field(default_factory=dict)
    mean_similarity: float = 1.0
    flagged_keys: list[str] = Field(default_factory=list)
    drift_detected: bool = False
    threshold: float = 0.85


class HallucinationDriftResult(BaseModel):
    """Result of hallucination rate drift/acceleration detection."""

    detector: str = "hallucination"
    current_slope: float = 0.0
    acceleration_points: list[dict] = Field(default_factory=list)
    drift_detected: bool = False
    rate_of_change: float = 0.0
    threshold_breach: bool = False


class ToolSelectionDrift(BaseModel):
    """Result of tool call distribution shift analysis."""

    detector: str = "tool_selection"
    js_divergence: float = 0.0
    added_tools: list[str] = Field(default_factory=list)
    removed_tools: list[str] = Field(default_factory=list)
    distribution_shift: dict[str, float] = Field(default_factory=dict)
    drift_detected: bool = False
    threshold: float = 0.2


class PromptBehaviorDrift(BaseModel):
    """Result of prompt response embedding shift detection."""

    detector: str = "prompt_behavior"
    mean_pairwise_distance: float = 0.0
    current_distance: float = 0.0
    shift_magnitude: float = 0.0
    drift_detected: bool = False
    threshold: float = 0.3


class TenantDriftSnapshot(BaseModel):
    """Per-factory drift detection result."""

    tenant_id: str
    metric_name: str
    historical_mean: float = 0.0
    current_value: float = 0.0
    deviation: float = 0.0
    anomaly: AnomalyScore = Field(default_factory=AnomalyScore)
    drift_detected: bool = False


class SeasonalBaseline(BaseModel):
    """Seasonal baseline model with hour-of-day and day-of-week patterns."""

    model_config = {"protected_namespaces": ()}
    model_name: str
    hour_of_day_means: dict[int, float] = Field(default_factory=dict)
    day_of_week_means: dict[int, float] = Field(default_factory=dict)
    training_points: int = 0


class DriftAlert(BaseModel):
    """Alert generated from drift detection."""

    alert_id: str
    detector: str
    severity: Literal["info", "warning", "critical"] = "info"
    message: str = ""
    threshold_breached: float = 0.0


class AggregatedDriftReport(BaseModel):
    """Complete aggregated drift report from all detectors."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    embedding_drift: EmbeddingDriftResult | None = None
    hallucination_drift: HallucinationDriftResult | None = None
    rca_degradation: float = 0.0
    tool_selection_drift: ToolSelectionDrift | None = None
    prompt_behavior_drift: PromptBehaviorDrift | None = None
    tenant_drifts: list[TenantDriftSnapshot] = Field(default_factory=list)
    rolling_windows: list[DriftMetric] = Field(default_factory=list)
    seasonal_anomalies: list[AnomalyScore] = Field(default_factory=list)
    alerts: list[DriftAlert] = Field(default_factory=list)
    summary: str = ""
