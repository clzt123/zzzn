from __future__ import annotations

import threading
from datetime import datetime
from typing import Any, Optional

from cognition.continuum_fabric.schemas import ContinuumFabricReport
from cognition.continuum_fabric.recursive_cognition import RecursiveCognitionContinuumBuilder
from cognition.continuum_fabric.meta_reasoning import MetaReasoningPersistenceEngine
from cognition.continuum_fabric.long_horizon_memory import LongHorizonIntelligenceMemoryEngine
from cognition.continuum_fabric.cognition_topology import CognitionContinuityTopologyBuilder
from cognition.continuum_fabric.semantic_inheritance import SemanticCivilizationInheritancePropagator
from cognition.continuum_fabric.multi_gen_synthesis import MultiGenerationalCognitionSynthesisEngine
from cognition.continuum_fabric.cognition_stabilizer import AutonomousCognitionStabilizer


__version__: str = "1.0.0"

PREFIX = "CCF"


class ContinuumFabricEngine:
    """Singleton engine that orchestrates all seven continuum fabric components."""

    _instance: Optional[ContinuumFabricEngine] = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> ContinuumFabricEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._recursive_cognition = RecursiveCognitionContinuumBuilder()
        self._meta_reasoning = MetaReasoningPersistenceEngine()
        self._long_horizon_memory = LongHorizonIntelligenceMemoryEngine()
        self._cognition_topology = CognitionContinuityTopologyBuilder()
        self._semantic_inheritance = SemanticCivilizationInheritancePropagator()
        self._multi_gen_synthesis = MultiGenerationalCognitionSynthesisEngine()
        self._cognition_stabilizer = AutonomousCognitionStabilizer()
        self._initialized = True

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (primarily for testing)."""
        with cls._lock:
            cls._instance = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def assess(self, data: dict[str, Any] | None = None) -> ContinuumFabricReport:
        """Run a full continuum fabric assessment and return a report."""
        payload = data or {}

        rc_result = self._recursive_cognition.process(payload.get("recursive_cognition"))
        mr_result = self._meta_reasoning.process(payload.get("meta_reasoning"))
        lh_result = self._long_horizon_memory.process(payload.get("long_horizon_memory"))
        ct_result = self._cognition_topology.process(payload.get("cognition_topology"))
        si_result = self._semantic_inheritance.process(payload.get("semantic_inheritance"))
        mg_result = self._multi_gen_synthesis.process(payload.get("multi_gen_synthesis"))
        cs_result = self._cognition_stabilizer.process(payload.get("cognition_stabilization"))

        rc_schema = self._recursive_cognition.to_schema(rc_result)
        mr_schema = self._meta_reasoning.to_schema(mr_result)
        lh_schema = self._long_horizon_memory.to_schema(lh_result)
        ct_schema = self._cognition_topology.to_schema(ct_result)
        si_schema = self._semantic_inheritance.to_schema(si_result)
        mg_schema = self._multi_gen_synthesis.to_schema(mg_result)
        cs_schema = self._cognition_stabilizer.to_schema(cs_result)

        scores = [
            rc_schema.continuum_coherence,
            mr_schema.cross_temporal_coherence,
            lh_schema.memory_integrity,
            ct_schema.topology_stability,
            si_schema.inheritance_fidelity,
            mg_schema.synthesis_quality,
            cs_schema.stability_achieved,
        ]
        overall = sum(scores) / len(scores)

        summary_parts = [
            f"Recursive cognition coherence: {rc_schema.continuum_coherence:.3f}",
            f"Meta-reasoning coherence: {mr_schema.cross_temporal_coherence:.3f}",
            f"Memory integrity: {lh_schema.memory_integrity:.3f}",
            f"Topology stability: {ct_schema.topology_stability:.3f}",
            f"Inheritance fidelity: {si_schema.inheritance_fidelity:.3f}",
            f"Synthesis quality: {mg_schema.synthesis_quality:.3f}",
            f"Stabilisation success: {cs_schema.stabilization_success}",
        ]

        return ContinuumFabricReport(
            recursive_cognition=rc_schema,
            meta_reasoning=mr_schema,
            long_horizon_memory=lh_schema,
            cognition_topology=ct_schema,
            semantic_inheritance=si_schema,
            multi_gen_synthesis=mg_schema,
            cognition_stabilization=cs_schema,
            overall_continuum_score=round(overall, 6),
            summary=" | ".join(summary_parts),
        )
