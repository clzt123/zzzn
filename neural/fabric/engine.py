"""neural/fabric/engine — singleton neural fabric engine (prefix NF)"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from neural.fabric.schemas import NeuralFabricReport
from neural.fabric.semantic_graph import EnterpriseSemanticGraphBuilder
from neural.fabric.federated_memory import FederatedIntelligenceMemoryEngine
from neural.fabric.reasoning_graph import CrossDomainReasoningGraphBuilder
from neural.fabric.ops_cognition_mesh import OperationalCognitionMeshBuilder
from neural.fabric.strategic_linker import StrategicIntelligenceLinker
from neural.fabric.lineage_propagator import SemanticLineagePropagator
from neural.fabric.ontology_versioner import OntologyVersionManager


class NeuralFabricEngine:
    """Singleton engine that composes all neural fabric components."""

    _instance: NeuralFabricEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.semantic_builder = EnterpriseSemanticGraphBuilder()
        self.federated_memory = FederatedIntelligenceMemoryEngine()
        self.reasoning_builder = CrossDomainReasoningGraphBuilder()
        self.ops_cognition_builder = OperationalCognitionMeshBuilder()
        self.strategic_linker = StrategicIntelligenceLinker()
        self.lineage_propagator = SemanticLineagePropagator()
        self.ontology_versioner = OntologyVersionManager()

    @classmethod
    def get_instance(cls) -> NeuralFabricEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> NeuralFabricReport:
        payload = data or {}
        PREFIX = "NF"
        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        # Process 7 data keys
        sg_result = self.semantic_builder.build(payload.get("semantic_graph", {}))
        sg = self.semantic_builder.to_schema(sg_result)

        fm_result = self.federated_memory.store(payload.get("federated_memory", {}))
        fm = self.federated_memory.to_schema(fm_result)

        rg_result = self.reasoning_builder.build(payload.get("reasoning_graph", {}))
        rg = self.reasoning_builder.to_schema(rg_result)

        oc_result = self.ops_cognition_builder.build(payload.get("ops_cognition_mesh", {}))
        oc = self.ops_cognition_builder.to_schema(oc_result)

        sl_result = self.strategic_linker.link(payload.get("strategic_link", {}))
        sl = self.strategic_linker.to_schema(sl_result)

        lp_result = self.lineage_propagator.propagate(
            payload.get("lineage_propagation", {})
        )
        lp = self.lineage_propagator.to_schema(lp_result)

        ov_result = self.ontology_versioner.version(payload.get("ontology_version", {}))
        ov = self.ontology_versioner.to_schema(ov_result)

        # Compute overall status
        statuses = [
            sg.graph_health,
            fm.federation_status,
            rg.reasoning_status,
            oc.mesh_health,
            sl.linkage_status,
            lp.propagation_status,
        ]

        critical_count = sum(
            1 for s in statuses
            if s in ("critical", "fragmented", "disconnected", "stale", "stalled")
        )
        warning_count = sum(
            1 for s in statuses
            if s in ("warning", "degraded", "partial", "incomplete", "misaligned", "propagating")
        )

        if critical_count > 1:
            overall_status = "critical"
        elif critical_count > 0 or warning_count > 1:
            overall_status = "warning"
        else:
            overall_status = "healthy"

        return NeuralFabricReport(
            report_id=report_id,
            semantic_graph=sg,
            federated_memory=fm,
            reasoning_graph=rg,
            ops_cognition_mesh=oc,
            strategic_link=sl,
            lineage_propagation=lp,
            ontology_version=ov,
            overall_status=overall_status,
            summary=f"Neural Fabric assessment complete. "
            f"Graph: {sg.graph_health}, "
            f"Federation: {fm.federation_status}, "
            f"Reasoning: {rg.reasoning_status}, "
            f"Mesh: {oc.mesh_health}, "
            f"Linkage: {sl.linkage_status}, "
            f"Propagation: {lp.propagation_status}, "
            f"Ontology: v{ov.semver}",
        )
