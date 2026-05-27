"""simulation/continuum/engine — singleton continuum simulation engine composing all 7 sub-engines"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Any

from simulation.continuum.schemas import (
    PREFIX,
    CivilizationContinuityReplay,
    ConstitutionalFutureReplay,
    ContinuityResilienceScore,
    ContinuumSimulationReport,
    EcosystemSurvivabilitySimulation,
    ExistentialStressTest,
    GovernanceImmortalitySimulation,
    LongHorizonDeterministicReplay,
)
from simulation.continuum.continuity_replay import CivilizationContinuityReplayEngine
from simulation.continuum.constitutional_replay import ConstitutionalFutureReplayEngine
from simulation.continuum.ecosystem_survivability import EcosystemSurvivabilitySimulator
from simulation.continuum.governance_immortality import GovernanceImmortalitySimulator
from simulation.continuum.long_horizon_replay import LongHorizonDeterministicReplayEngine
from simulation.continuum.existential_stress import ExistentialStressTester
from simulation.continuum.resilience_scorer import ContinuityResilienceScorer


class ContinuumSimulationEngine:
    """Singleton engine composing all seven continuum simulation components
    and producing a unified ContinuumSimulationReport."""

    _instance: ContinuumSimulationEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.continuity_engine = CivilizationContinuityReplayEngine()
        self.constitutional_engine = ConstitutionalFutureReplayEngine()
        self.ecosystem_simulator = EcosystemSurvivabilitySimulator()
        self.immortality_simulator = GovernanceImmortalitySimulator()
        self.horizon_engine = LongHorizonDeterministicReplayEngine()
        self.stress_tester = ExistentialStressTester()
        self.resilience_scorer = ContinuityResilienceScorer()

    @classmethod
    def get_instance(cls) -> ContinuumSimulationEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> ContinuumSimulationReport:
        data = data or {}
        seed = data.get("seed", 42)

        all_continuity: list[CivilizationContinuityReplay] = []
        all_constitutional: list[ConstitutionalFutureReplay] = []
        all_ecosystem: list[EcosystemSurvivabilitySimulation] = []
        all_immortality: list[GovernanceImmortalitySimulation] = []
        all_horizon: list[LongHorizonDeterministicReplay] = []
        all_stress: list[ExistentialStressTest] = []
        resilience_score: ContinuityResilienceScore | None = None

        # 1. Continuity Replay
        continuity_data = data.get("continuity_data", {})
        if continuity_data:
            result = self.continuity_engine.replay(continuity_data, seed)
            all_continuity.append(self.continuity_engine.to_schema(result))

        # 2. Constitutional Future Replay
        constitutional_data = data.get("constitutional_data", {})
        if constitutional_data:
            result = self.constitutional_engine.replay(constitutional_data, seed)
            all_constitutional.append(self.constitutional_engine.to_schema(result))

        # 3. Ecosystem Survivability Simulation
        ecosystem_data = data.get("ecosystem_data", {})
        if ecosystem_data:
            result = self.ecosystem_simulator.simulate(ecosystem_data, seed)
            all_ecosystem.append(self.ecosystem_simulator.to_schema(result))

        # 4. Governance Immortality Simulation
        immortality_data = data.get("immortality_data", {})
        if immortality_data:
            result = self.immortality_simulator.simulate(immortality_data, seed)
            all_immortality.append(self.immortality_simulator.to_schema(result))

        # 5. Long Horizon Deterministic Replay
        horizon_data = data.get("horizon_data", {})
        if horizon_data:
            result = self.horizon_engine.replay(horizon_data, seed)
            all_horizon.append(self.horizon_engine.to_schema(result))

        # 6. Existential Stress Test
        stress_data = data.get("stress_data", {})
        if stress_data:
            result = self.stress_tester.test(stress_data, seed)
            all_stress.append(self.stress_tester.to_schema(result))

        # 7. Continuity Resilience Score
        resilience_data = data.get("resilience_data", {})
        if resilience_data:
            result = self.resilience_scorer.score(resilience_data)
            resilience_score = self.resilience_scorer.to_schema(result)

        # Compute overall simulation score
        total_components = sum(
            1
            for x in [
                all_continuity,
                all_constitutional,
                all_ecosystem,
                all_immortality,
                all_horizon,
                all_stress,
            ]
            if x
        )
        if resilience_score:
            total_components += 1

        if total_components > 0:
            scores: list[float] = []

            for r in all_continuity:
                scores.append(r.replay_integrity)
            for c in all_constitutional:
                scores.append(c.future_replay_fidelity)
            for e in all_ecosystem:
                scores.append(e.survival_probability * 100.0)
            for g in all_immortality:
                scores.append(g.immortality_score)
            for h in all_horizon:
                scores.append(h.horizon_fidelity)
            for s in all_stress:
                scores.append(s.stress_resilience)
            if resilience_score:
                scores.append(resilience_score.overall_continuity_resilience * 100.0)

            overall_score = sum(scores) / len(scores) if scores else 100.0
        else:
            overall_score = 100.0

        # Summary
        if total_components > 0:
            total_items = sum(
                len(x)
                for x in [
                    all_continuity,
                    all_constitutional,
                    all_ecosystem,
                    all_immortality,
                    all_horizon,
                    all_stress,
                ]
            )
            if resilience_score:
                total_items += 1
            summary = (
                f"Continuum simulation completed: {total_items} results across "
                f"{total_components} components; overall score {overall_score:.1f}%"
            )
        else:
            summary = "No continuum simulation data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return ContinuumSimulationReport(
            report_id=report_id,
            continuity_replays=all_continuity,
            constitutional_replays=all_constitutional,
            ecosystem_simulations=all_ecosystem,
            immortality_simulations=all_immortality,
            horizon_replays=all_horizon,
            stress_tests=all_stress,
            resilience_score=resilience_score,
            overall_simulation_score=round(overall_score, 2),
            summary=summary,
        )
