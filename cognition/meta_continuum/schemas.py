from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


__version__: str = "1.0.0"

PREFIX = "CMC"


def _make_id(suffix: str) -> str:
    return f"{PREFIX}-{suffix}-{uuid.uuid4().hex[:8]}"


def _make_report_id() -> str:
    return f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


# ---------------------------------------------------------------------------
# Schema 1 — RecursiveMetaCognitionFabric
# ---------------------------------------------------------------------------

class RecursiveMetaCognitionFabric(BaseModel):
    __version__: str = "1.0.0"
    fabric_id: str = Field(default_factory=lambda: _make_id("RMCF"))
    recursion_layers: int = Field(default=0, ge=0)
    self_reference_depth: int = Field(default=0, ge=0)
    meta_cognition_coherence: float = Field(default=0.0, ge=0.0, le=1.0)
    fabric_stability: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 2 — CivilizationSemanticContinuity
# ---------------------------------------------------------------------------

class CivilizationSemanticContinuity(BaseModel):
    __version__: str = "1.0.0"
    continuity_id: str = Field(default_factory=lambda: _make_id("CSC"))
    semantic_domains: list[str] = Field(default_factory=list)
    cross_domain_mappings: int = Field(default=0, ge=0)
    semantic_coherence: float = Field(default=0.0, ge=0.0, le=1.0)
    continuity_preservation: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 3 — LongHorizonReasoningInheritance
# ---------------------------------------------------------------------------

class LongHorizonReasoningInheritance(BaseModel):
    __version__: str = "1.0.0"
    inheritance_id: str = Field(default_factory=lambda: _make_id("LHRI"))
    reasoning_lineage: list[str] = Field(default_factory=list)
    horizon_depth: int = Field(default=0, ge=0)
    inheritance_coherence: float = Field(default=0.0, ge=0.0, le=1.0)
    cross_temporal_consistency: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 4 — CognitionTranscendenceTopology
# ---------------------------------------------------------------------------

class CognitionTranscendenceTopology(BaseModel):
    __version__: str = "1.0.0"
    topology_id: str = Field(default_factory=lambda: _make_id("CTT"))
    transcendence_nodes: list[str] = Field(default_factory=list)
    transcendence_edges: list[str] = Field(default_factory=list)
    topology_complexity: float = Field(default=0.0, ge=0.0, le=1.0)
    transcendence_path_count: int = Field(default=0, ge=0)


# ---------------------------------------------------------------------------
# Schema 5 — AutonomousCognitionPersistence
# ---------------------------------------------------------------------------

class AutonomousCognitionPersistence(BaseModel):
    __version__: str = "1.0.0"
    persistence_id: str = Field(default_factory=lambda: _make_id("ACP"))
    persistence_duration_cycles: int = Field(default=0, ge=0)
    cognition_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    degradation_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    persistence_health: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 6 — IntelligenceLineageSynthesis
# ---------------------------------------------------------------------------

class IntelligenceLineageSynthesis(BaseModel):
    __version__: str = "1.0.0"
    synthesis_id: str = Field(default_factory=lambda: _make_id("ILS"))
    source_intelligences: list[str] = Field(default_factory=list)
    synthesized_insights: list[str] = Field(default_factory=list)
    synthesis_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    lineage_coverage: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 7 — MetaMemoryStabilization
# ---------------------------------------------------------------------------

class MetaMemoryStabilization(BaseModel):
    __version__: str = "1.0.0"
    stabilization_id: str = Field(default_factory=lambda: _make_id("MMS"))
    memory_fragments: list[str] = Field(default_factory=list)
    stabilization_cycles: int = Field(default=0, ge=0)
    memory_integrity: float = Field(default=0.0, ge=0.0, le=1.0)
    stabilization_success: bool = Field(default=False)


# ---------------------------------------------------------------------------
# Schema 8 — MetaContinuumReport
# ---------------------------------------------------------------------------

class MetaContinuumReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = Field(default_factory=_make_report_id)
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    recursive_meta_cognition: Optional[RecursiveMetaCognitionFabric] = Field(default=None)
    semantic_continuity: Optional[CivilizationSemanticContinuity] = Field(default=None)
    long_horizon_reasoning: Optional[LongHorizonReasoningInheritance] = Field(default=None)
    cognition_transcendence: Optional[CognitionTranscendenceTopology] = Field(default=None)
    autonomous_persistence: Optional[AutonomousCognitionPersistence] = Field(default=None)
    intelligence_lineage: Optional[IntelligenceLineageSynthesis] = Field(default=None)
    meta_memory_stabilization: Optional[MetaMemoryStabilization] = Field(default=None)

    overall_meta_continuum_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = Field(default="")
