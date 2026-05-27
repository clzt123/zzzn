from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


__version__: str = "1.0.0"


def _make_id(suffix: str) -> str:
    return f"CCF-{suffix}-{uuid.uuid4().hex[:8]}"


def _make_report_id() -> str:
    return f"CCF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


# ---------------------------------------------------------------------------
# Schema 1
# ---------------------------------------------------------------------------

class RecursiveCognitionContinuum(BaseModel):
    __version__: str = "1.0.0"
    continuum_id: str = Field(default_factory=lambda: _make_id("RCC"))
    recursion_depth: int = Field(default=0, ge=0)
    self_reference_loops: int = Field(default=0, ge=0)
    recursion_stability: float = Field(default=0.0, ge=0.0, le=1.0)
    continuum_coherence: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 2
# ---------------------------------------------------------------------------

class MetaReasoningPersistence(BaseModel):
    __version__: str = "1.0.0"
    persistence_id: str = Field(default_factory=lambda: _make_id("MRP"))
    reasoning_chain_length: int = Field(default=0, ge=0)
    persistence_strength: float = Field(default=0.0, ge=0.0, le=1.0)
    reasoning_decay_rate: float = Field(default=0.0, ge=0.0, le=1.0)
    cross_temporal_coherence: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 3
# ---------------------------------------------------------------------------

class LongHorizonIntelligenceMemory(BaseModel):
    __version__: str = "1.0.0"
    memory_id: str = Field(default_factory=lambda: _make_id("LHM"))
    memory_span_years: float = Field(default=0.0, ge=0.0)
    memory_integrity: float = Field(default=0.0, ge=0.0, le=1.0)
    retrieval_accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    temporal_compression_ratio: float = Field(default=0.0, ge=0.0)


# ---------------------------------------------------------------------------
# Schema 4
# ---------------------------------------------------------------------------

class CognitionContinuityTopology(BaseModel):
    __version__: str = "1.0.0"
    topology_id: str = Field(default_factory=lambda: _make_id("CCT"))
    cognitive_nodes: list[str] = Field(default_factory=list)
    continuity_edges: list[str] = Field(default_factory=list)
    topology_stability: float = Field(default=0.0, ge=0.0, le=1.0)
    continuity_path_count: int = Field(default=0, ge=0)


# ---------------------------------------------------------------------------
# Schema 5
# ---------------------------------------------------------------------------

class SemanticCivilizationInheritance(BaseModel):
    __version__: str = "1.0.0"
    inheritance_id: str = Field(default_factory=lambda: _make_id("SCI"))
    source_civilization: str = Field(default="unknown")
    inherited_semantics: list[str] = Field(default_factory=list)
    inheritance_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    semantic_drift: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 6
# ---------------------------------------------------------------------------

class MultiGenerationalCognitionSynthesis(BaseModel):
    __version__: str = "1.0.0"
    synthesis_id: str = Field(default_factory=lambda: _make_id("MGS"))
    generations_merged: int = Field(default=0, ge=0)
    synthesis_quality: float = Field(default=0.0, ge=0.0, le=1.0)
    cross_generation_insights: list[str] = Field(default_factory=list)
    synthesis_confidence: float = Field(default=0.0, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Schema 7
# ---------------------------------------------------------------------------

class AutonomousCognitionStabilization(BaseModel):
    __version__: str = "1.0.0"
    stabilization_id: str = Field(default_factory=lambda: _make_id("ACS"))
    instability_sources: list[str] = Field(default_factory=list)
    stabilization_actions: int = Field(default=0, ge=0)
    stability_achieved: float = Field(default=0.0, ge=0.0, le=1.0)
    stabilization_success: bool = Field(default=False)


# ---------------------------------------------------------------------------
# Schema 8  –  ContinuumFabricReport
# ---------------------------------------------------------------------------

class ContinuumFabricReport(BaseModel):
    __version__: str = "1.0.0"
    report_id: str = Field(default_factory=_make_report_id)
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    recursive_cognition: Optional[RecursiveCognitionContinuum] = Field(default=None)
    meta_reasoning: Optional[MetaReasoningPersistence] = Field(default=None)
    long_horizon_memory: Optional[LongHorizonIntelligenceMemory] = Field(default=None)
    cognition_topology: Optional[CognitionContinuityTopology] = Field(default=None)
    semantic_inheritance: Optional[SemanticCivilizationInheritance] = Field(default=None)
    multi_gen_synthesis: Optional[MultiGenerationalCognitionSynthesis] = Field(default=None)
    cognition_stabilization: Optional[AutonomousCognitionStabilization] = Field(default=None)

    overall_continuum_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = Field(default="")
