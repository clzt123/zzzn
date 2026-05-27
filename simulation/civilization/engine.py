"""simulation/civilization/engine — singleton civilization simulation engine composing all 7 sub-engines"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from simulation.civilization.schemas import (
    CivilizationReplay,
    CivilizationResilienceScore,
    CivilizationSimulationReport,
    CivilizationTimelineReplay,
    ConstitutionalMutationReplay,
    EcosystemEvolutionSimulation,
    GovernanceFutureSimulation,
    SovereigntyStressTest,
)
from simulation.civilization.civilization_replay import CivilizationReplayEngine
from simulation.civilization.governance_simulator import GovernanceFutureSimulator
from simulation.civilization.ecosystem_simulator import EcosystemEvolutionSimulator
from simulation.civilization.mutation_replay import ConstitutionalMutationReplayer
from simulation.civilization.stress_tester import SovereigntyStressTester
from simulation.civilization.resilience_scorer import CivilizationResilienceScorer
from simulation.civilization.timeline_replay import CivilizationTimelineReplayer

PREFIX = "SIMC"


class CivilizationSimulationEngine:
    """Singleton engine composing all seven civilization simulation components
    and producing a unified CivilizationSimulationReport."""

    _instance: CivilizationSimulationEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.replay_engine = CivilizationReplayEngine()
        self.governance_simulator = GovernanceFutureSimulator()
        self.ecosystem_simulator = EcosystemEvolutionSimulator()
        self.mutation_replayer = ConstitutionalMutationReplayer()
        self.stress_tester = SovereigntyStressTester()
        self.resilience_scorer = CivilizationResilienceScorer()
        self.timeline_replayer = CivilizationTimelineReplayer()

    @classmethod
    def get_instance(cls) -> CivilizationSimulationEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> CivilizationSimulationReport:
        data = data or {}
        seed = data.get("seed", 42)

        all_replays: list[CivilizationReplay] = []
        all_governance: list[GovernanceFutureSimulation] = []
        all_ecosystem: list[EcosystemEvolutionSimulation] = []
        all_mutation: list[ConstitutionalMutationReplay] = []
        all_stress: list[SovereigntyStressTest] = []
        all_resilience: list[CivilizationResilienceScore] = []
        all_timeline: list[CivilizationTimelineReplay] = []

        # 1. Civilization Replay
        replay_data = data.get("replay_data", {})
        if replay_data:
            result = self.replay_engine.replay(replay_data, seed)
            all_replays.append(self.replay_engine.to_schema(result))

        # 2. Governance Future Simulation
        governance_data = data.get("governance_sim_data", {})
        if governance_data:
            result = self.governance_simulator.simulate(governance_data, seed)
            all_governance.append(self.governance_simulator.to_schema(result))

        # 3. Ecosystem Evolution Simulation
        ecosystem_data = data.get("ecosystem_sim_data", {})
        if ecosystem_data:
            result = self.ecosystem_simulator.simulate(ecosystem_data, seed)
            all_ecosystem.append(self.ecosystem_simulator.to_schema(result))

        # 4. Constitutional Mutation Replay
        mutation_data = data.get("mutation_replay_data", {})
        if mutation_data:
            result = self.mutation_replayer.replay(mutation_data, seed)
            all_mutation.append(self.mutation_replayer.to_schema(result))

        # 5. Sovereignty Stress Test
        stress_data = data.get("stress_test_data", {})
        if stress_data:
            result = self.stress_tester.test(stress_data, seed)
            all_stress.append(self.stress_tester.to_schema(result))

        # 6. Civilization Resilience Score
        resilience_data = data.get("resilience_data", {})
        if resilience_data:
            result = self.resilience_scorer.score(resilience_data)
            all_resilience.append(self.resilience_scorer.to_schema(result))

        # 7. Civilization Timeline Replay
        timeline_data = data.get("timeline_data", {})
        if timeline_data:
            result = self.timeline_replayer.replay(timeline_data, seed)
            all_timeline.append(self.timeline_replayer.to_schema(result))

        # Compute overall simulation score
        total_components = sum(
            1
            for x in [
                all_replays,
                all_governance,
                all_ecosystem,
                all_mutation,
                all_stress,
                all_resilience,
                all_timeline,
            ]
            if x
        )

        if total_components > 0:
            scores: list[float] = []

            for r in all_replays:
                scores.append(r.replay_fidelity_pct)
            for g in all_governance:
                scores.append(g.simulation_confidence)
            for e in all_ecosystem:
                scores.append(e.final_equilibrium_score * 100.0)
            for m in all_mutation:
                scores.append(m.replay_consistency)
            for s in all_stress:
                scores.append(s.resilience_under_stress)
            for rs in all_resilience:
                scores.append(rs.overall_resilience * 100.0)
            for t in all_timeline:
                scores.append((1.0 - t.divergence_index) * 100.0)

            overall_score = sum(scores) / len(scores) if scores else 100.0
        else:
            overall_score = 100.0

        # Summary
        if total_components > 0:
            total_items = sum(
                len(x)
                for x in [
                    all_replays,
                    all_governance,
                    all_ecosystem,
                    all_mutation,
                    all_stress,
                    all_resilience,
                    all_timeline,
                ]
            )
            summary = f"Civilization simulation completed: {total_items} results across {total_components} components; overall score {overall_score:.1f}%"
        else:
            summary = "No civilization simulation data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return CivilizationSimulationReport(
            report_id=report_id,
            replays=all_replays,
            governance_simulations=all_governance,
            ecosystem_simulations=all_ecosystem,
            mutation_replays=all_mutation,
            stress_tests=all_stress,
            resilience_scores=all_resilience,
            timeline_replays=all_timeline,
            overall_simulation_score=round(overall_score, 2),
            summary=summary,
        )
