"""ConstitutionalEvolutionEngine — singleton orchestrator for autonomous constitutional evolution."""
from __future__ import annotations

import hashlib
import threading
from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from constitutional.evolution.autonomous_evolution import (
    AutonomousConstitutionalEvolutionEngine,
)
from constitutional.evolution.constitutional_replay import (
    SovereignConstitutionalReplayEngine,
)
from constitutional.evolution.continuity_amendments import (
    ContinuityPreservingAmendmentEngine,
)
from constitutional.evolution.inheritance_graph import (
    ConstitutionalInheritanceGraphBuilder,
)
from constitutional.evolution.mutation_controller import (
    AdaptiveMutationController,
)
from constitutional.evolution.mutation_simulator import (
    ConstitutionalMutationSimulator,
)
from constitutional.evolution.schemas import ConstitutionalEvolutionReport
from constitutional.evolution.survival_scorer import ConstitutionalSurvivalScorer


PREFIX = "CEV"


class ConstitutionalEvolutionEngine:
    """Singleton orchestrator composing all 7 Phase-9 constitutional evolution components.

    Uses double-checked locking for thread-safe singleton instantiation.
    """

    _instance: Optional[ConstitutionalEvolutionEngine] = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        # Only proceed if we are the first __init__ call (guarded by the lock in __new__)
        self._evolution: AutonomousConstitutionalEvolutionEngine = (
            AutonomousConstitutionalEvolutionEngine()
        )
        self._simulator: ConstitutionalMutationSimulator = (
            ConstitutionalMutationSimulator()
        )
        self._amendment: ContinuityPreservingAmendmentEngine = (
            ContinuityPreservingAmendmentEngine()
        )
        self._survival: ConstitutionalSurvivalScorer = ConstitutionalSurvivalScorer()
        self._controller: AdaptiveMutationController = AdaptiveMutationController()
        self._inheritance: ConstitutionalInheritanceGraphBuilder = (
            ConstitutionalInheritanceGraphBuilder()
        )
        self._replay: SovereignConstitutionalReplayEngine = (
            SovereignConstitutionalReplayEngine()
        )

    def __new__(cls) -> ConstitutionalEvolutionEngine:
        if cls._instance is None:
            with cls._lock:
                # Double-check
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (useful for testing)."""
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any]) -> ConstitutionalEvolutionReport:
        """Run a full constitutional evolution assessment across all 7 components.

        Parameters
        ----------
        data : dict
            Top-level keys:
            - evolution : dict — fed to evolution engine
            - mutation : dict — fed to mutation simulator
            - amendment : dict — fed to amendment engine
            - survival : dict — fed to survival scorer
            - control : dict — fed to mutation controller
            - inheritance : dict — fed to inheritance graph builder
            - replay : dict — fed to replay engine

        Returns
        -------
        ConstitutionalEvolutionReport
        """
        # 1. Evolution
        evolution_raw = self._evolution.evolve(data.get("evolution", {}))
        evolution = self._evolution.to_schema(evolution_raw)

        # 2. Mutation simulation
        mutation_raw = self._simulator.simulate(data.get("mutation", {}))
        mutation = self._simulator.to_schema(mutation_raw)
        mutations = [mutation]

        # 3. Continuity amendment
        amendment_raw = self._amendment.create(data.get("amendment", {}))
        amendment = self._amendment.to_schema(amendment_raw)
        amendments = [amendment]

        # 4. Survival scoring
        survival_raw = self._survival.score(data.get("survival", {}))
        survival_score = self._survival.to_schema(survival_raw)

        # 5. Mutation control
        control_raw = self._controller.control(data.get("control", {}))
        mutation_control = self._controller.to_schema(control_raw)

        # 6. Inheritance graph
        inheritance_raw = self._inheritance.build(data.get("inheritance", {}))
        inheritance_graph = self._inheritance.to_schema(inheritance_raw)

        # 7. Replay
        replay_raw = self._replay.record(data.get("replay", {}))
        replay = self._replay.to_schema(replay_raw)
        replays = [replay]

        # 8. Overall evolution score
        overall_score: float = round(
            (
                evolution.evolution_fitness
                + mutation.mutation_impact_score
                + survival_score.overall_survival_score
                + mutation_control.control_effectiveness
                + inheritance_graph.inheritance_integrity
                + replay.replay_fidelity
            )
            / 6.0,
            4,
        )

        # Build report ID: CEV-YYYYMMDD-HHMMSS-xxxxxxxx
        now = datetime.utcnow()
        report_id = (
            f"{PREFIX}-{now.strftime('%Y%m%d')}-{now.strftime('%H%M%S')}"
            f"-{uuid4().hex[:8]}"
        )

        # Compute summary hash
        summary_content = (
            f"{report_id}{overall_score}{evolution.evolution_fitness}"
        )
        summary_hash = hashlib.sha256(summary_content.encode("utf-8")).hexdigest()[:16]

        return ConstitutionalEvolutionReport(
            report_id=report_id,
            generated_at=now,
            evolution=evolution,
            mutations=mutations,
            amendments=amendments,
            survival_score=survival_score,
            mutation_control=mutation_control,
            inheritance_graph=inheritance_graph,
            replays=replays,
            overall_evolution_score=overall_score,
            summary=(
                f"Autonomous constitutional evolution assessment completed. "
                f"Score: {overall_score}. Hash: {summary_hash}."
            ),
        )


# Module-level convenience accessor
def get_engine() -> ConstitutionalEvolutionEngine:
    return ConstitutionalEvolutionEngine()
