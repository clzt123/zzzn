from __future__ import annotations

import threading
from datetime import datetime
from typing import Any

from constitutional.metagovernance.amendment_survivability import (
    AmendmentSurvivabilityModelEngine,
)
from constitutional.metagovernance.constitutional_lineage import (
    SovereignConstitutionalLineageEngine,
)
from constitutional.metagovernance.constitutional_transcendence import (
    ConstitutionalTranscendenceEngine,
)
from constitutional.metagovernance.governance_continuity import (
    GovernanceContinuityGraphBuilder,
)
from constitutional.metagovernance.immortality_replay import (
    ConstitutionalImmortalityReplayEngine,
)
from constitutional.metagovernance.recursive_inheritance import (
    RecursiveGovernanceInheritanceEngine,
)
from constitutional.metagovernance.schemas import MetaGovernanceReport
from constitutional.metagovernance.self_evolving_meta import (
    SelfEvolvingMetaConstitutionEngine,
)


class MetaGovernanceEngine:
    """Singleton engine for comprehensive meta-governance assessment.

    Aggregates all seven meta-governance dimensions into a unified report,
    computing an overall metagovernance score from component evaluations.
    """

    _instance: MetaGovernanceEngine | None = None
    _lock: threading.Lock = threading.Lock()

    PREFIX = "CMG"

    def __new__(cls) -> MetaGovernanceEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(
        self, data: dict[str, Any] | None = None
    ) -> MetaGovernanceReport:
        data = data if data is not None else {}

        # 1. Self-Evolving Meta
        sem_engine = SelfEvolvingMetaConstitutionEngine(
            data.get("self_evolving_meta", {})
        )
        sem_result = sem_engine.assess()
        self_evolving_meta = sem_engine.to_schema(sem_result)

        # 2. Constitutional Transcendence
        ct_engine = ConstitutionalTranscendenceEngine(
            data.get("constitutional_transcendence", {})
        )
        ct_result = ct_engine.assess()
        constitutional_transcendence = ct_engine.to_schema(ct_result)

        # 3. Recursive Governance Inheritance
        ri_engine = RecursiveGovernanceInheritanceEngine(
            data.get("recursive_inheritance", {})
        )
        ri_result = ri_engine.assess()
        recursive_inheritance = ri_engine.to_schema(ri_result)

        # 4. Constitutional Immortality Replay
        ir_engine = ConstitutionalImmortalityReplayEngine(
            data.get("immortality_replay", {})
        )
        ir_result = ir_engine.assess()
        immortality_replay = ir_engine.to_schema(ir_result)

        # 5. Amendment Survivability
        as_engine = AmendmentSurvivabilityModelEngine(
            data.get("amendment_survivability", {})
        )
        as_result = as_engine.assess()
        amendment_survivability = as_engine.to_schema(as_result)

        # 6. Governance Continuity Graph
        gc_engine = GovernanceContinuityGraphBuilder(
            data.get("governance_continuity", {})
        )
        gc_result = gc_engine.assess()
        governance_continuity = gc_engine.to_schema(gc_result)

        # 7. Sovereign Constitutional Lineage
        cl_engine = SovereignConstitutionalLineageEngine(
            data.get("constitutional_lineage", {})
        )
        cl_result = cl_engine.assess()
        constitutional_lineage = cl_engine.to_schema(cl_result)

        # Aggregate component scores
        scores: list[float] = [
            self_evolving_meta.meta_adaptation_score,
            constitutional_transcendence.transcendence_progress,
            recursive_inheritance.inheritance_fidelity,
            immortality_replay.replay_fidelity,
            amendment_survivability.survival_probability,
            governance_continuity.graph_density,
            constitutional_lineage.lineage_integrity,
        ]
        overall_metagovernance_score = round(sum(scores) / len(scores), 4)

        summary = self._generate_summary(overall_metagovernance_score, scores)

        return MetaGovernanceReport(
            generated_at=datetime.utcnow(),
            self_evolving_meta=self_evolving_meta,
            constitutional_transcendence=constitutional_transcendence,
            recursive_inheritance=recursive_inheritance,
            immortality_replay=immortality_replay,
            amendment_survivability=amendment_survivability,
            governance_continuity=governance_continuity,
            constitutional_lineage=constitutional_lineage,
            overall_metagovernance_score=overall_metagovernance_score,
            summary=summary,
        )

    def _generate_summary(
        self, overall_score: float, scores: list[float]
    ) -> str:
        if overall_score >= 0.8:
            rating = "Excellent"
        elif overall_score >= 0.6:
            rating = "Good"
        elif overall_score >= 0.4:
            rating = "Moderate"
        else:
            rating = "Needs Improvement"

        component_names: list[str] = [
            "Self-Evolving Meta",
            "Constitutional Transcendence",
            "Recursive Inheritance",
            "Immortality Replay",
            "Amendment Survivability",
            "Governance Continuity",
            "Constitutional Lineage",
        ]

        score_details = ", ".join(
            f"{name}: {score:.2f}"
            for name, score in zip(component_names, scores)
        )

        return (
            f"Meta-Governance Assessment: {rating} "
            f"(Overall Score: {overall_score:.2f}). "
            f"Component Scores: [{score_details}]"
        )
