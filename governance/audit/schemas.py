"""governance/audit/schemas — Pydantic v2 schemas for governance audit"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class AuditSeverity(StrEnum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class AuditRule(BaseModel):
    """A single governance rule definition."""

    rule_id: str
    name: str
    description: str
    severity: AuditSeverity = AuditSeverity.MEDIUM
    category: str = "general"
    enabled: bool = True


class SchemaViolation(BaseModel):
    """A schema-level violation (missing __version__, untyped field, etc.)."""

    file_path: str
    violation_type: Literal["missing_version", "untyped_field", "missing_schema", "deprecated_pattern"]
    message: str
    severity: AuditSeverity = AuditSeverity.HIGH
    line_number: int | None = None


class CrossLayerImportViolation(BaseModel):
    """A forbidden cross-layer import detected."""

    source_file: str
    target_module: str
    import_statement: str
    violation_rule: str
    severity: AuditSeverity = AuditSeverity.CRITICAL


class ObservabilityGap(BaseModel):
    """Missing observability instrumentation."""

    file_path: str
    gap_type: Literal["missing_metrics", "missing_tracing", "missing_logging", "missing_alerts"]
    function_name: str | None = None
    message: str
    severity: AuditSeverity = AuditSeverity.MEDIUM


class MissingRollbackDoc(BaseModel):
    """Missing rollback documentation for a module."""

    module_name: str
    expected_path: str
    severity: AuditSeverity = AuditSeverity.HIGH


class UnversionedPrompt(BaseModel):
    """A prompt template without version tracking."""

    prompt_path: str
    prompt_name: str
    severity: AuditSeverity = AuditSeverity.MEDIUM


class UntypedPayload(BaseModel):
    """A function using dict instead of Pydantic model for payloads."""

    file_path: str
    function_name: str
    parameter_name: str
    line_number: int | None = None
    severity: AuditSeverity = AuditSeverity.MEDIUM


class GovernancePolicyDrift(BaseModel):
    """Drift between configured policy and actual metrics."""

    policy_name: str
    configured_value: str
    actual_value: str
    drift_pct: float = 0.0
    severity: AuditSeverity = AuditSeverity.HIGH


class AuditReport(BaseModel):
    """Complete governance audit report."""

    report_id: str
    __version__: str = "1.0.0"
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    total_violations: int = 0
    schema_violations: list[SchemaViolation] = Field(default_factory=list)
    cross_layer_violations: list[CrossLayerImportViolation] = Field(default_factory=list)
    observability_gaps: list[ObservabilityGap] = Field(default_factory=list)
    missing_rollback_docs: list[MissingRollbackDoc] = Field(default_factory=list)
    unversioned_prompts: list[UnversionedPrompt] = Field(default_factory=list)
    untyped_payloads: list[UntypedPayload] = Field(default_factory=list)
    policy_drifts: list[GovernancePolicyDrift] = Field(default_factory=list)
    rules_checked: list[str] = Field(default_factory=list)
    passed_rules: list[str] = Field(default_factory=list)
    failed_rules: list[str] = Field(default_factory=list)
    summary: str = ""
