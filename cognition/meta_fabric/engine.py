"""CMF engine — MetaFabricEngine singleton composing all cognition components."""
from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Any

from cognition.meta_fabric.autonomous_adaptation import AutonomousCognitionAdapter
from cognition.meta_fabric.intelligence_lineage import IntelligenceLineagePropagator
from cognition.meta_fabric.long_horizon_cognition import LongHorizonCognitionEngine
from cognition.meta_fabric.meta_cognition import MetaCognitionGraphBuilder
from cognition.meta_fabric.multi_domain_synthesis import MultiDomainSynthesisEngine
from cognition.meta_fabric.recursive_reasoning import RecursiveReasoningTopologyBuilder
from cognition.meta_fabric.schemas import (
    AutonomousCognitionAdaptation,
    IntelligenceLineage,
    LongHorizonCognition,
    MetaCognitionGraph,
    MetaFabricReport,
    MultiDomainSynthesis,
    RecursiveReasoningTopology,
    SemanticCivilizationMemory,
)
from cognition.meta_fabric.semantic_memory import SemanticCivilizationMemoryEngine


class MetaFabricEngine:
    """Singleton engine that composes all 7 cognition components.

    Uses double-checked locking for thread-safe singleton initialization.
    """

    _instance: MetaFabricEngine | None = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> MetaFabricEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._meta_cognition = MetaCognitionGraphBuilder()
        self._reasoning = RecursiveReasoningTopologyBuilder()
        self._lineage = IntelligenceLineagePropagator()
        self._adaptation = AutonomousCognitionAdapter()
        self._memory = SemanticCivilizationMemoryEngine()
        self._synthesis = MultiDomainSynthesisEngine()
        self._horizon = LongHorizonCognitionEngine()
        self._initialized = True

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (useful for testing)."""
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any]) -> MetaFabricReport:
        """Run the full meta-cognition assessment pipeline.

        Data keys:
            meta_cognition_data: dict for MetaCognitionGraphBuilder.build()
            reasoning_data: dict for RecursiveReasoningTopologyBuilder.build()
            lineage_data: dict for IntelligenceLineagePropagator.propagate()
            adaptation_data: dict for AutonomousCognitionAdapter.adapt()
            memory_data: dict for SemanticCivilizationMemoryEngine.store()
            synthesis_data: dict for MultiDomainSynthesisEngine.synthesize()
            horizon_data: dict for LongHorizonCognitionEngine.project()

        Returns:
            MetaFabricReport with all assessment results and overall score.
        """
        # --- Meta-Cognition Graph ---
        mc_data: dict[str, Any] = data.get("meta_cognition_data", {})
        mc_result = self._meta_cognition.build(mc_data)
        meta_graph: MetaCognitionGraph = self._meta_cognition.to_schema(mc_result)

        # --- Recursive Reasoning Topologies ---
        rr_data_list: list[dict[str, Any]] = data.get("reasoning_data", [])
        if not isinstance(rr_data_list, list):
            rr_data_list = []
        topologies: list[RecursiveReasoningTopology] = []
        for rr_data in rr_data_list:
            rr_result = self._reasoning.build(rr_data)
            topologies.append(self._reasoning.to_schema(rr_result))

        # --- Intelligence Lineages ---
        il_data_list: list[dict[str, Any]] = data.get("lineage_data", [])
        if not isinstance(il_data_list, list):
            il_data_list = []
        lineages: list[IntelligenceLineage] = []
        for il_data in il_data_list:
            il_result = self._lineage.propagate(il_data)
            lineages.append(self._lineage.to_schema(il_result))

        # --- Autonomous Adaptation ---
        aa_data_list: list[dict[str, Any]] = data.get("adaptation_data", [])
        if not isinstance(aa_data_list, list):
            aa_data_list = []
        adaptations: list[AutonomousCognitionAdaptation] = []
        for aa_data in aa_data_list:
            aa_result = self._adaptation.adapt(aa_data)
            adaptations.append(self._adaptation.to_schema(aa_result))

        # --- Semantic Memories ---
        sm_data_list: list[dict[str, Any]] = data.get("memory_data", [])
        if not isinstance(sm_data_list, list):
            sm_data_list = []
        memories: list[SemanticCivilizationMemory] = []
        for sm_data in sm_data_list:
            sm_result = self._memory.store(sm_data)
            memories.append(self._memory.to_schema(sm_result))

        # --- Multi-Domain Syntheses ---
        mds_data_list: list[dict[str, Any]] = data.get("synthesis_data", [])
        if not isinstance(mds_data_list, list):
            mds_data_list = []
        syntheses: list[MultiDomainSynthesis] = []
        for mds_data in mds_data_list:
            mds_result = self._synthesis.synthesize(mds_data)
            syntheses.append(self._synthesis.to_schema(mds_result))

        # --- Long-Horizon Cognitions ---
        lhc_data_list: list[dict[str, Any]] = data.get("horizon_data", [])
        if not isinstance(lhc_data_list, list):
            lhc_data_list = []
        long_horizon_cognitions: list[LongHorizonCognition] = []
        for lhc_data in lhc_data_list:
            lhc_result = self._horizon.project(lhc_data)
            long_horizon_cognitions.append(self._horizon.to_schema(lhc_result))

        # --- Overall cognition score ---
        scores: list[float] = []
        if meta_graph.meta_reasoning_score > 0:
            scores.append(meta_graph.meta_reasoning_score)
        for t in topologies:
            scores.append(t.topology_stability)
        for l in lineages:
            scores.append(l.lineage_integrity_pct / 100.0)
        for a in adaptations:
            scores.append(1.0 if a.adaptation_success else 0.0)
        for m in memories:
            scores.append(m.memory_integrity / 100.0)
        for s in syntheses:
            scores.append(s.synthesis_confidence)
        for lh in long_horizon_cognitions:
            scores.append(lh.long_term_stability)

        overall_cognition_score = round(sum(scores) / len(scores), 4) if scores else 0.0

        # --- Report ID ---
        now = datetime.utcnow()
        ts = now.strftime("%Y%m%d-%H%M%S")
        short_hash = uuid.uuid4().hex[:8]
        report_id = f"CMF-{ts}-{short_hash}"

        # --- Summary ---
        summary_parts = [
            f"MetaGraph(nodes={len(mc_result['nodes'])}, edges={len(mc_result['edges'])})",
            f"Topologies({len(topologies)})",
            f"Lineages({len(lineages)})",
            f"Adaptations({len(adaptations)})",
            f"Memories({len(memories)})",
            f"Syntheses({len(syntheses)})",
            f"HorizonCognitions({len(long_horizon_cognitions)})",
            f"Score={overall_cognition_score:.4f}",
        ]
        summary = " | ".join(summary_parts)

        return MetaFabricReport(
            report_id=report_id,
            generated_at=now,
            meta_graph=meta_graph,
            topologies=topologies,
            lineages=lineages,
            adaptations=adaptations,
            memories=memories,
            syntheses=syntheses,
            long_horizon_cognitions=long_horizon_cognitions,
            overall_cognition_score=overall_cognition_score,
            summary=summary,
        )
