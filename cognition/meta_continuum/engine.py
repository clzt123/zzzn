from __future__ import annotations

import threading
from typing import Any, Optional

from cognition.meta_continuum.schemas import MetaContinuumReport
from cognition.meta_continuum.recursive_meta_cognition import RecursiveMetaCognitionFabricBuilder
from cognition.meta_continuum.semantic_continuity import CivilizationSemanticContinuityEngine
from cognition.meta_continuum.long_horizon_reasoning import LongHorizonReasoningInheritanceEngine
from cognition.meta_continuum.cognition_transcendence import CognitionTranscendenceTopologyBuilder
from cognition.meta_continuum.autonomous_persistence import AutonomousCognitionPersistenceEngine
from cognition.meta_continuum.intelligence_lineage import IntelligenceLineageSynthesisEngine
from cognition.meta_continuum.meta_memory_stabilizer import MetaMemoryStabilizer


__version__: str = "1.0.0"

PREFIX = "CMC"


class MetaContinuumEngine:
    """Singleton engine that orchestrates all seven meta-continuum components."""

    _instance: Optional[MetaContinuumEngine] = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> MetaContinuumEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._recursive_meta_cognition = RecursiveMetaCognitionFabricBuilder()
        self._semantic_continuity = CivilizationSemanticContinuityEngine()
        self._long_horizon_reasoning = LongHorizonReasoningInheritanceEngine()
        self._cognition_transcendence = CognitionTranscendenceTopologyBuilder()
        self._autonomous_persistence = AutonomousCognitionPersistenceEngine()
        self._intelligence_lineage = IntelligenceLineageSynthesisEngine()
        self._meta_memory_stabilizer = MetaMemoryStabilizer()
        self._initialized = True

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (primarily for testing)."""
        with cls._lock:
            cls._instance = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def assess(self, data: dict[str, Any] | None = None) -> MetaContinuumReport:
        """Run a full meta-continuum assessment and return a report."""
        payload = data or {}

        rmc_result = self._recursive_meta_cognition.process(payload.get("recursive_meta_cognition"))
        sc_result = self._semantic_continuity.process(payload.get("semantic_continuity"))
        lhr_result = self._long_horizon_reasoning.process(payload.get("long_horizon_reasoning"))
        ct_result = self._cognition_transcendence.process(payload.get("cognition_transcendence"))
        ap_result = self._autonomous_persistence.process(payload.get("autonomous_persistence"))
        il_result = self._intelligence_lineage.process(payload.get("intelligence_lineage"))
        mms_result = self._meta_memory_stabilizer.process(payload.get("meta_memory_stabilization"))

        rmc_schema = self._recursive_meta_cognition.to_schema(rmc_result)
        sc_schema = self._semantic_continuity.to_schema(sc_result)
        lhr_schema = self._long_horizon_reasoning.to_schema(lhr_result)
        ct_schema = self._cognition_transcendence.to_schema(ct_result)
        ap_schema = self._autonomous_persistence.to_schema(ap_result)
        il_schema = self._intelligence_lineage.to_schema(il_result)
        mms_schema = self._meta_memory_stabilizer.to_schema(mms_result)

        scores = [
            rmc_schema.fabric_stability,
            sc_schema.continuity_preservation,
            lhr_schema.cross_temporal_consistency,
            ct_schema.topology_complexity,
            ap_schema.persistence_health,
            il_schema.lineage_coverage,
            mms_schema.memory_integrity,
        ]
        overall = sum(scores) / len(scores)

        summary_parts = [
            f"Recursive meta-cognition fabric stability: {rmc_schema.fabric_stability:.3f}",
            f"Semantic continuity preservation: {sc_schema.continuity_preservation:.3f}",
            f"Long-horizon cross-temporal consistency: {lhr_schema.cross_temporal_consistency:.3f}",
            f"Cognition transcendence topology complexity: {ct_schema.topology_complexity:.3f}",
            f"Autonomous persistence health: {ap_schema.persistence_health:.3f}",
            f"Intelligence lineage coverage: {il_schema.lineage_coverage:.3f}",
            f"Meta-memory stabilisation success: {mms_schema.stabilization_success}",
        ]

        return MetaContinuumReport(
            recursive_meta_cognition=rmc_schema,
            semantic_continuity=sc_schema,
            long_horizon_reasoning=lhr_schema,
            cognition_transcendence=ct_schema,
            autonomous_persistence=ap_schema,
            intelligence_lineage=il_schema,
            meta_memory_stabilization=mms_schema,
            overall_meta_continuum_score=round(overall, 6),
            summary=" | ".join(summary_parts),
        )
