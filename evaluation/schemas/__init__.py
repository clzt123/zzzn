"""evaluation/schemas — typed schemas for RCA evaluation framework"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

__version__ = "1.0.0"


class GroundTruth(BaseModel):
    """Ground truth labels for a golden RCA case."""
    expected_root_causes: list[str] = Field(
        default_factory=list,
        description="Expected root cause descriptions (free text)",
    )
    expected_risk_level: Literal["high", "medium", "low", "none"] = "low"
    expected_requires_human_review: bool = False
    min_expected_confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    expected_citation_sources: list[str] = Field(
        default_factory=list,
        description="Source identifiers that should appear in citations",
    )


class GoldenRCACase(BaseModel):
    """A single golden RCA test case with input and ground truth."""
    case_id: str = Field(..., description="Unique case identifier, e.g. RCA-GOLDEN-001")
    description: str = Field(..., description="Human-readable case description")
    defect_code: str
    symptom: str = Field(..., min_length=5, max_length=2000)
    station: str | None = None
    production_line: str | None = None
    material_batch: str | None = None
    equipment_id: str | None = None
    ground_truth: GroundTruth
    tags: list[str] = Field(default_factory=list)


class SourceContext(BaseModel):
    """Source documents the AI had access to during analysis."""
    graph_context: list[dict] = Field(default_factory=list)
    rag_context: list[dict] = Field(default_factory=list)
    sql_context: list[dict] = Field(default_factory=list)
    mes_context: list[dict] = Field(default_factory=list)


class HallucinationScore(BaseModel):
    """Quantitative hallucination score for a single case."""
    case_id: str
    overall_score: float = Field(ge=0.0, le=1.0)
    claim_level_score: float = Field(ge=0.0, le=1.0)
    citation_grounding_score: float = Field(ge=0.0, le=1.0)
    evidence_support_score: float = Field(ge=0.0, le=1.0)
    hallucinated_claims: list[str] = Field(default_factory=list)
    grounded_claims: list[str] = Field(default_factory=list)
    risk_level: Literal["none", "low", "medium", "high"] = "none"


class CitationVerification(BaseModel):
    """Citation verification result for a single case."""
    case_id: str
    citations_provided: int
    citations_verified: int
    orphan_citations: int
    missing_expected_sources: list[str] = Field(default_factory=list)
    score: float = Field(ge=0.0, le=1.0)


class ConfidenceCalibration(BaseModel):
    """Confidence calibration data for a single case."""
    case_id: str
    reported_confidence: float = Field(ge=0.0, le=1.0)
    actual_correctness: float = Field(ge=0.0, le=1.0)
    calibration_error: float
    is_calibrated: bool


class AggregateCalibration(BaseModel):
    """Aggregated calibration curve data across all cases."""
    bins: list[dict] = Field(default_factory=list)
    ece: float = Field(default=0.0)
    mce: float = Field(default=0.0)
    interpretation: str = ""


class CaseResult(BaseModel):
    """Complete evaluation result for a single RCA case."""
    case_id: str
    passed: bool
    hallucination: HallucinationScore
    citation: CitationVerification
    calibration: ConfidenceCalibration
    latency_ms: float = 0.0
    raw_output: dict = Field(default_factory=dict)
    errors: list[str] = Field(default_factory=list)


class RegressionResult(BaseModel):
    """Regression detection result comparing current vs baseline."""
    baseline_commit: str = ""
    current_commit: str = ""
    regressions_detected: bool = False
    degraded_metrics: list[dict] = Field(default_factory=list)
    improved_metrics: list[dict] = Field(default_factory=list)
    unchanged_metrics: list[dict] = Field(default_factory=list)
    summary: str = ""


class BenchmarkReport(BaseModel):
    """Complete benchmark report."""
    report_id: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    __version__: str = "1.0.0"
    total_cases: int = 0
    passed_cases: int = 0
    failed_cases: int = 0
    pass_rate: float = 0.0
    aggregate_hallucination_score: float = 0.0
    aggregate_citation_score: float = 0.0
    aggregate_calibration: AggregateCalibration = Field(default_factory=AggregateCalibration)
    regression: RegressionResult | None = None
    case_results: list[CaseResult] = Field(default_factory=list)
    summary: str = ""


class BenchmarkConfig(BaseModel):
    """Configuration for benchmark execution."""
    mode: Literal["offline", "online"] = "offline"
    cases: list[str] = Field(default_factory=list)
    hallucination_threshold: float = Field(default=0.3, ge=0.0, le=1.0)
    citation_score_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    calibration_error_threshold: float = Field(default=0.3, ge=0.0, le=1.0)
    regression_tolerance: float = Field(default=0.05)
    output_dir: str = "evaluation/reports/output"
    baseline_path: str | None = None
