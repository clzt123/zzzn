from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Any

from planetary.knowledge_continuum.schemas import (
    CrossCulturalKnowledgeBridge,
    FederatedSemanticEvolution,
    GlobalCausalGraph,
    GlobalKnowledgeContinuumSegment,
    KnowledgeDecayProjection,
    LongHorizonKnowledgeFidelity,
    MultilingualIndustrialKnowledgeFusion,
    PlanetaryKnowledgeReport,
)
from planetary.knowledge_continuum.continuum_segment import GlobalKnowledgeContinuumManager
from planetary.knowledge_continuum.semantic_evolution import FederatedSemanticEvolutionTracker
from planetary.knowledge_continuum.multilingual_fusion import MultilingualIndustrialKnowledgeFusionEngine
from planetary.knowledge_continuum.knowledge_fidelity import LongHorizonKnowledgeFidelityMonitor
from planetary.knowledge_continuum.global_causal import GlobalCausalGraphBuilder
from planetary.knowledge_continuum.cross_cultural import CrossCulturalKnowledgeBridgeEngine
from planetary.knowledge_continuum.knowledge_decay import KnowledgeDecayProjectionModeler

PREFIX: str = "PKC"


class PlanetaryKnowledgeEngine:
    """Singleton engine composing all 7 knowledge continuum components.

    Performs a full planetary knowledge continuum assessment and produces a
    comprehensive PlanetaryKnowledgeReport with overall knowledge score.
    """

    _instance: PlanetaryKnowledgeEngine | None = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        pass

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance. Useful for testing."""
        with cls._lock:
            cls._instance = None

    @classmethod
    def get_instance(cls) -> PlanetaryKnowledgeEngine:
        """Get the singleton instance (double-checked locking)."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    def assess(self, data: dict[str, Any] | None = None) -> PlanetaryKnowledgeReport:
        payload = data or {}

        # 1. Knowledge Continuum Segment
        continuum_mgr = GlobalKnowledgeContinuumManager(payload.get("continuum", {}))
        continuum_result = continuum_mgr.run()
        continuum = continuum_mgr.to_schema(continuum_result)

        # 2. Semantic Evolution
        semantic_tracker = FederatedSemanticEvolutionTracker(payload.get("semantic", {}))
        semantic_result = semantic_tracker.run()
        semantic = semantic_tracker.to_schema(semantic_result)

        # 3. Multilingual Fusion
        fusion_engine = MultilingualIndustrialKnowledgeFusionEngine(payload.get("multilingual", {}))
        fusion_result = fusion_engine.run()
        fusion = fusion_engine.to_schema(fusion_result)

        # 4. Knowledge Fidelity
        fidelity_monitor = LongHorizonKnowledgeFidelityMonitor(payload.get("fidelity", {}))
        fidelity_result = fidelity_monitor.run()
        fidelity = fidelity_monitor.to_schema(fidelity_result)

        # 5. Global Causal Graph
        causal_builder = GlobalCausalGraphBuilder(payload.get("causal", {}))
        causal_result = causal_builder.run()
        causal = causal_builder.to_schema(causal_result)

        # 6. Cross-Cultural Bridge
        bridge_engine = CrossCulturalKnowledgeBridgeEngine(payload.get("cross_cultural", {}))
        bridge_result = bridge_engine.run()
        bridge = bridge_engine.to_schema(bridge_result)

        # 7. Knowledge Decay Projection
        decay_modeler = KnowledgeDecayProjectionModeler(payload.get("decay", {}))
        decay_result = decay_modeler.run()
        decay = decay_modeler.to_schema(decay_result)

        # Compute overall score
        overall = self._compute_overall(continuum, semantic, fusion, fidelity, causal, bridge, decay)
        summary = self._generate_summary(overall)

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return PlanetaryKnowledgeReport(
            report_id=report_id,
            generated_at=datetime.utcnow(),
            continuum_segment=continuum,
            semantic_evolution=semantic,
            multilingual_fusion=fusion,
            knowledge_fidelity=fidelity,
            global_causal=causal,
            cross_cultural=bridge,
            knowledge_decay=decay,
            overall_planetary_knowledge_score=round(overall, 4),
            summary=summary,
        )

    def _compute_overall(
        self,
        continuum: GlobalKnowledgeContinuumSegment,
        semantic: FederatedSemanticEvolution,
        fusion: MultilingualIndustrialKnowledgeFusion,
        fidelity: LongHorizonKnowledgeFidelity,
        causal: GlobalCausalGraph,
        bridge: CrossCulturalKnowledgeBridge,
        decay: KnowledgeDecayProjection,
    ) -> float:
        components: list[float] = [
            continuum.segment_coverage,
            semantic.convergence_score,
            fusion.semantic_preservation_score,
            fidelity.fidelity_score,
            causal.graph_completeness,
            bridge.translation_equivalence_score,
            decay.current_retention_rate,
        ]
        total = sum(c for c in components)
        return min(1.0, total / float(len(components)))

    def _generate_summary(self, overall: float) -> str:
        if overall >= 0.8:
            return f"Planetary knowledge continuum is highly robust and well-preserved (score: {overall:.4f})."
        elif overall >= 0.5:
            return f"Planetary knowledge continuum shows moderate coherence with room for improvement (score: {overall:.4f})."
        else:
            return f"Planetary knowledge continuum requires significant development and preservation efforts (score: {overall:.4f})."
