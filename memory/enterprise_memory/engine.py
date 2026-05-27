"""memory/enterprise_memory/engine — singleton enterprise memory engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from .schemas import EnterpriseMemoryReport, PREFIX
from .knowledge_continuum import KnowledgeContinuumManager
from .causal_memory import RCACausalMemoryNetwork
from .operator_experience import OperatorExperienceAccumulator
from .governance_lineage import GovernanceLineageTracker
from .strategic_trace import StrategicDecisionTracer
from .retrieval import MemoryRetrievalEngine as MemoryRetrievalEngineComponent
from .consolidation import MemoryConsolidationEngine as MemoryConsolidationEngineComponent


class EnterpriseMemoryEngine:
    """Singleton engine that composes all enterprise memory components."""

    _instance: EnterpriseMemoryEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.knowledge_continuum = KnowledgeContinuumManager()
        self.causal_memory = RCACausalMemoryNetwork()
        self.operator_experience = OperatorExperienceAccumulator()
        self.governance_lineage = GovernanceLineageTracker()
        self.strategic_trace = StrategicDecisionTracer()
        self.memory_retrieval = MemoryRetrievalEngineComponent()
        self.memory_consolidation = MemoryConsolidationEngineComponent()

    @classmethod
    def get_instance(cls) -> EnterpriseMemoryEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> EnterpriseMemoryReport:
        data = data or {}

        # Run each component with its portion of data
        kc_data = data.get("knowledge_continuum", data.get("kc_data", {}))
        cm_data = data.get("causal_memory", data.get("cm_data", {}))
        oe_data = data.get("operator_experience", data.get("oe_data", {}))
        gl_data = data.get("governance_lineage", data.get("gl_data", {}))
        st_data = data.get("strategic_trace", data.get("st_data", {}))
        mr_data = data.get("memory_retrieval", data.get("mr_data", {}))
        mc_data = data.get("memory_consolidation", data.get("mc_data", {}))

        kc_result = self.knowledge_continuum.run(kc_data if kc_data else None)
        cm_result = self.causal_memory.run(cm_data if cm_data else None)
        oe_result = self.operator_experience.run(oe_data if oe_data else None)
        gl_result = self.governance_lineage.run(gl_data if gl_data else None)
        st_result = self.strategic_trace.run(st_data if st_data else None)
        mr_result = self.memory_retrieval.run(mr_data if mr_data else None)
        mc_result = self.memory_consolidation.run(mc_data if mc_data else None)

        kc_schema = self.knowledge_continuum.to_schema(kc_result)
        cm_schema = self.causal_memory.to_schema(cm_result)
        oe_schema = self.operator_experience.to_schema(oe_result)
        gl_schema = self.governance_lineage.to_schema(gl_result)
        st_schema = self.strategic_trace.to_schema(st_result)
        mr_schema = self.memory_retrieval.to_schema(mr_result)
        mc_schema = self.memory_consolidation.to_schema(mc_result)

        # Compute overall_memory_score: mean of all 7 component scores
        scores = [
            kc_schema.segment_coverage,
            cm_schema.memory_retention,
            oe_schema.experience_level,
            gl_schema.governance_fidelity,
            st_schema.decision_quality,
            mr_schema.retrieval_precision,
            mc_schema.knowledge_compression_ratio,
        ]
        overall_memory_score = round(sum(scores) / len(scores), 4)

        # Generate summary string
        summary_parts = []
        if kc_schema.knowledge_domain:
            summary_parts.append(
                f"Knowledge: {kc_schema.knowledge_domain} "
                f"({kc_schema.segment_coverage:.2f} coverage)"
            )
        if cm_schema.root_cause:
            summary_parts.append(
                f"RCA: {cm_schema.root_cause[:50]} "
                f"({cm_schema.memory_retention:.2f} retention)"
            )
        if oe_schema.skill_domain:
            summary_parts.append(
                f"Ops: {oe_schema.skill_domain} "
                f"({oe_schema.experience_level:.2f} level)"
            )
        if gl_schema.policy_name:
            summary_parts.append(
                f"Governance: {gl_schema.policy_name} "
                f"({gl_schema.governance_fidelity:.2f} fidelity)"
            )
        if st_schema.decision_description:
            summary_parts.append(
                f"Decision: {st_schema.decision_description[:40]} "
                f"({st_schema.decision_quality:.2f} quality)"
            )
        if mr_schema.query_text:
            summary_parts.append(
                f"Retrieval: {mr_schema.retrieval_precision:.2f} precision "
                f"@ {mr_schema.retrieval_latency:.4f}s"
            )
        if mc_schema.segments_consolidated > 0:
            summary_parts.append(
                f"Consolidation: {mc_schema.segments_consolidated} segments "
                f"({mc_schema.knowledge_compression_ratio:.4f} ratio)"
            )

        summary = "; ".join(summary_parts) if summary_parts else "Enterprise memory assessment complete"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return EnterpriseMemoryReport(
            report_id=report_id,
            generated_at=datetime.utcnow(),
            knowledge_continuum=kc_schema,
            causal_memory=cm_schema,
            operator_experience=oe_schema,
            governance_lineage=gl_schema,
            strategic_trace=st_schema,
            memory_retrieval=mr_schema,
            memory_consolidation=mc_schema,
            overall_memory_score=overall_memory_score,
            summary=summary,
        )
