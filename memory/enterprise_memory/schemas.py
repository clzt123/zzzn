"""memory/enterprise_memory/schemas — Pydantic v2 schemas for enterprise memory"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

PREFIX = "MEM"


class KnowledgeContinuumSegment(BaseModel):
    """Segment of the knowledge continuum capturing domain insights over a time period."""

    __version__: str = "1.0.0"
    segment_id: str = ""
    time_period_start: datetime = Field(default_factory=datetime.utcnow)
    time_period_end: datetime = Field(default_factory=datetime.utcnow)
    knowledge_domain: str = ""
    key_insights: list[str] = Field(default_factory=list)
    segment_coverage: float = Field(default=0.0, ge=0.0, le=1.0)
    segment_hash: str = ""


class RCACausalMemoryNode(BaseModel):
    """RCA causal memory node maintaining full graph lineage."""

    __version__: str = "1.0.0"
    node_id: str = ""
    root_cause: str = ""
    causal_links: list[str] = Field(default_factory=list)
    related_incidents: list[str] = Field(default_factory=list)
    causal_strength: float = Field(default=0.0, ge=0.0, le=1.0)
    memory_retention: float = Field(default=0.0, ge=0.0, le=1.0)
    node_hash: str = ""


class OperatorExperienceArtifact(BaseModel):
    """Anonymized operator experience artifact with consent tracking."""

    __version__: str = "1.0.0"
    artifact_id: str = ""
    operator_id: str = "anon"
    skill_domain: str = ""
    experience_level: float = Field(default=0.0, ge=0.0, le=1.0)
    lessons_learned: list[str] = Field(default_factory=list)
    artifact_hash: str = ""


class GovernanceLineageRecord(BaseModel):
    """Immutable and auditable governance lineage record."""

    __version__: str = "1.0.0"
    record_id: str = ""
    policy_name: str = ""
    policy_versions: list[str] = Field(default_factory=list)
    decision_timeline: list[str] = Field(default_factory=list)
    governance_fidelity: float = Field(default=1.0, ge=0.0, le=1.0)
    lineage_hash: str = ""


class StrategicDecisionTrace(BaseModel):
    """Trace of a strategic decision with outcome observation."""

    __version__: str = "1.0.0"
    trace_id: str = ""
    decision_description: str = ""
    decision_context: str = ""
    outcome_observed: str = ""
    decision_quality: float = Field(default=0.0, ge=0.0, le=1.0)
    trace_hash: str = ""


class MemoryRetrievalQuery(BaseModel):
    """Memory retrieval query with precision and latency tracking."""

    __version__: str = "1.0.0"
    query_id: str = ""
    query_text: str = ""
    retrieved_segments: list[str] = Field(default_factory=list)
    retrieval_precision: float = Field(default=0.0, ge=0.0, le=1.0)
    retrieval_latency: float = Field(default=0.0, ge=0.0)
    query_hash: str = ""


class MemoryConsolidationEvent(BaseModel):
    """Memory consolidation event tracking compression and strategy."""

    __version__: str = "1.0.0"
    consolidation_id: str = ""
    segments_consolidated: int = Field(default=0, ge=0)
    consolidation_strategy: str = ""
    knowledge_compression_ratio: float = Field(default=0.0, ge=0.0)
    consolidation_hash: str = ""


class EnterpriseMemoryReport(BaseModel):
    """Complete enterprise memory report composing all sub-components."""

    __version__: str = "1.0.0"
    report_id: str = ""
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    knowledge_continuum: KnowledgeContinuumSegment | None = None
    causal_memory: RCACausalMemoryNode | None = None
    operator_experience: OperatorExperienceArtifact | None = None
    governance_lineage: GovernanceLineageRecord | None = None
    strategic_trace: StrategicDecisionTrace | None = None
    memory_retrieval: MemoryRetrievalQuery | None = None
    memory_consolidation: MemoryConsolidationEvent | None = None
    overall_memory_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = ""
