from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


PREFIX: str = "RTM"


def _make_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:16]}"


def _make_report_id() -> str:
    return f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


class TelemetryIngestion(BaseModel):
    __version__: str = "1.0.0"

    ingestion_id: str = Field(default_factory=lambda: _make_id(f"{PREFIX}-TI"))
    source_streams: list[str] = Field(default_factory=list)
    ingestion_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    batch_size: int = Field(default=0, ge=0)
    data_freshness_ms: float = Field(default=0.0, ge=0.0)


class DriftConvergence(BaseModel):
    __version__: str = "1.0.0"

    convergence_id: str = Field(default_factory=lambda: _make_id(f"{PREFIX}-DC"))
    drift_detected: bool = Field(default=False)
    drift_magnitude: float = Field(default=0.0, ge=0.0, le=1.0)
    convergence_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    convergence_steps: int = Field(default=0, ge=0)


class SignalNormalization(BaseModel):
    __version__: str = "1.0.0"

    normalization_id: str = Field(default_factory=lambda: _make_id(f"{PREFIX}-SN"))
    raw_signal_count: int = Field(default=0, ge=0)
    normalized_signals: list[str] = Field(default_factory=list)
    normalization_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    signal_hash: str = Field(default="")


class HumanFeedbackCorrelation(BaseModel):
    __version__: str = "1.0.0"

    correlation_id: str = Field(default_factory=lambda: _make_id(f"{PREFIX}-HF"))
    feedback_samples: int = Field(default=0, ge=0)
    correlation_score: float = Field(default=0.0, ge=0.0, le=1.0)
    feedback_labels: list[str] = Field(default_factory=list)
    correlation_strength: float = Field(default=0.0, ge=0.0, le=1.0)


class FactoryBehaviorFingerprint(BaseModel):
    __version__: str = "1.0.0"

    fingerprint_id: str = Field(default_factory=lambda: _make_id(f"{PREFIX}-FB"))
    factory_signatures: list[str] = Field(default_factory=list)
    fingerprint_hash: str = Field(default="")
    behavior_stability: float = Field(default=0.0, ge=0.0, le=1.0)
    anomaly_deviation: float = Field(default=0.0, ge=0.0, le=1.0)


class LiveAnomalyStream(BaseModel):
    __version__: str = "1.0.0"

    stream_id: str = Field(default_factory=lambda: _make_id(f"{PREFIX}-LA"))
    anomaly_count: int = Field(default=0, ge=0)
    anomaly_types: list[str] = Field(default_factory=list)
    stream_integrity: float = Field(default=0.0, ge=0.0, le=1.0)
    last_anomaly_hash: str = Field(default="")


class RealityConsistencyScore(BaseModel):
    __version__: str = "1.0.0"

    consistency_id: str = Field(default_factory=lambda: _make_id(f"{PREFIX}-RC"))
    overall_consistency: float = Field(default=0.0, ge=0.0, le=1.0)
    signal_consistency: float = Field(default=0.0, ge=0.0, le=1.0)
    feedback_consistency: float = Field(default=0.0, ge=0.0, le=1.0)
    drift_alignment: float = Field(default=0.0, ge=0.0, le=1.0)


class RealityTelemetryReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = Field(default_factory=_make_report_id)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    telemetry_ingestion: Optional[TelemetryIngestion] = Field(default=None)
    drift_convergence: Optional[DriftConvergence] = Field(default=None)
    signal_normalization: Optional[SignalNormalization] = Field(default=None)
    human_feedback_correlation: Optional[HumanFeedbackCorrelation] = Field(default=None)
    factory_behavior_fingerprint: Optional[FactoryBehaviorFingerprint] = Field(default=None)
    live_anomaly_stream: Optional[LiveAnomalyStream] = Field(default=None)
    reality_consistency_score: Optional[RealityConsistencyScore] = Field(default=None)
    overall_telemetry_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = Field(default="")
