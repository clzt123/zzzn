from __future__ import annotations

import hashlib
import json
import random
import threading
from datetime import datetime
from typing import Any, Dict, Optional

from simulation.metacivilization.schemas import (
    PREFIX,
    MetaCivilizationSimulationReport,
)
from simulation.metacivilization.civilization_replay import (
    TranscendentCivilizationReplayEngine,
)
from simulation.metacivilization.constitutional_immortality import (
    ConstitutionalImmortalitySimulator,
)
from simulation.metacivilization.meta_governance_future import (
    MetaGovernanceFutureModelEngine,
)
from simulation.metacivilization.inheritance_replay import (
    CivilizationInheritanceReplayEngine,
)
from simulation.metacivilization.long_horizon_continuity import (
    LongHorizonDeterministicContinuityEngine,
)
from simulation.metacivilization.survivability_stress import (
    SovereigntySurvivabilityStressTester,
)
from simulation.metacivilization.resilience_scorer import (
    TranscendenceResilienceScorer,
)


class MetaCivilizationSimulationEngine:
    """Singleton engine for metacivilization simulation assessment."""

    _instance: Optional[MetaCivilizationSimulationEngine] = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> MetaCivilizationSimulationEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def __init__(self) -> None:
        if not hasattr(self, "_initialized"):
            self._initialized: bool = True

    def _derive_seed(self, data: dict[str, Any]) -> int:
        seed_value = data.get("seed")
        if seed_value is not None:
            hasher = hashlib.sha256()
            hasher.update(str(seed_value).encode("utf-8"))
            seed_digest: str = hasher.hexdigest()
            return int(seed_digest[:8], 16)
        return random.randint(0, 2**31 - 1)

    def _build_serializable_data(self, data: dict[str, Any], seed: int) -> dict[str, Any]:
        rng = random.Random(seed)

        snapshots_candidates: list[str] = [
            "civilization_alpha",
            "civilization_beta",
            "civilization_gamma",
            "civilization_delta",
        ]
        snapshots: list[str] = data.get("snapshots", snapshots_candidates)

        replay_data: dict[str, Any] = {"snapshots": snapshots}
        if seed is not None:
            replay_data["_seed"] = seed

        immortality_data: dict[str, Any] = {
            "scenarios": data.get(
                "immortality_scenarios",
                [
                    "eternal_constitution",
                    "adaptive_amendment",
                    "generational_renewal",
                ],
            ),
            "steps": data.get("immortality_steps", 30),
            "fidelity": data.get("immortality_fidelity", 0.85 + rng.random() * 0.1),
        }

        governance_data: dict[str, Any] = {
            "trajectories": data.get(
                "governance_trajectories",
                [
                    "democratic_consensus",
                    "technocratic_meritocracy",
                    "federated_sovereignty",
                ],
            ),
            "branching_factor": data.get("governance_branching", 3),
            "horizon_years": data.get("governance_horizon", 300.0),
        }

        inheritance_data: dict[str, Any] = {
            "lineages": data.get(
                "inheritance_lineages",
                [
                    "ancient_foundation",
                    "classical_legacy",
                    "modern_synthesis",
                ],
            ),
        }

        continuity_data: dict[str, Any] = {
            "timeline": data.get(
                "continuity_timeline",
                [
                    "era_formation",
                    "crisis_adaptation",
                    "stable_equilibrium",
                ],
            ),
        }

        stress_data: dict[str, Any] = {
            "scenarios": data.get(
                "stress_scenarios",
                ["resource_exhaustion", "existential_threat", "internal_collapse"],
            ),
            "breaking_point": data.get("stress_breaking", False),
            "recovery": data.get("stress_recovery", 0.7 + rng.random() * 0.2),
        }

        resilience_data: dict[str, Any] = {
            "capacity": data.get("resilience_capacity", 0.75 + rng.random() * 0.15),
            "velocity": data.get("resilience_velocity", 0.6 + rng.random() * 0.2),
            "readiness": data.get("resilience_readiness", 0.7 + rng.random() * 0.15),
        }

        return {
            "replay": replay_data,
            "immortality": immortality_data,
            "governance": governance_data,
            "inheritance": inheritance_data,
            "continuity": continuity_data,
            "stress": stress_data,
            "resilience": resilience_data,
        }

    def assess(
        self, data: dict[str, Any] | None = None
    ) -> MetaCivilizationSimulationReport:
        data = data or {}
        seed: int = self._derive_seed(data)
        serializable = self._build_serializable_data(data, seed)

        replay_result = (
            TranscendentCivilizationReplayEngine(serializable["replay"])
            .run()
        )
        immortality_result = (
            ConstitutionalImmortalitySimulator(serializable["immortality"])
            .run()
        )
        governance_result = (
            MetaGovernanceFutureModelEngine(serializable["governance"])
            .run()
        )
        inheritance_result = (
            CivilizationInheritanceReplayEngine(serializable["inheritance"])
            .run()
        )
        continuity_result = (
            LongHorizonDeterministicContinuityEngine(serializable["continuity"])
            .run()
        )
        stress_result = (
            SovereigntySurvivabilityStressTester(serializable["stress"])
            .run()
        )
        resilience_result = (
            TranscendenceResilienceScorer(serializable["resilience"])
            .run()
        )

        replay_engine = TranscendentCivilizationReplayEngine()
        immortality_engine = ConstitutionalImmortalitySimulator()
        governance_engine = MetaGovernanceFutureModelEngine()
        inheritance_engine = CivilizationInheritanceReplayEngine()
        continuity_engine = LongHorizonDeterministicContinuityEngine()
        stress_engine = SovereigntySurvivabilityStressTester()
        resilience_engine = TranscendenceResilienceScorer()

        transcendent_replay = replay_engine.to_schema(replay_result)
        constitutional_immortality = immortality_engine.to_schema(
            immortality_result
        )
        meta_governance = governance_engine.to_schema(governance_result)
        civilization_inheritance = inheritance_engine.to_schema(
            inheritance_result
        )
        long_horizon = continuity_engine.to_schema(continuity_result)
        sovereignty_stress = stress_engine.to_schema(stress_result)
        transcendence_resilience = resilience_engine.to_schema(
            resilience_result
        )

        scores: list[float] = [
            replay_result["replay_integrity"],
            immortality_result["immortality_probability"],
            governance_result["model_confidence"],
            inheritance_result["replay_accuracy"],
            continuity_result["determinism_score"],
            stress_result["stress_resilience_index"],
            resilience_result["overall_transcendence_resilience"],
        ]
        overall_score: float = round(sum(scores) / len(scores), 4)

        summary_parts: list[str] = []
        if replay_result.get("determinism_verified"):
            summary_parts.append("Civilization replay determinism verified")
        if not stress_result.get("breaking_point_detected"):
            summary_parts.append("No breaking point detected in stress tests")
        if resilience_result.get("overall_transcendence_resilience", 0) > 0.7:
            summary_parts.append("High transcendence resilience")
        summary_parts.append(
            f"Overall metacivilization simulation score: {overall_score:.2f}"
        )
        summary: str = ". ".join(summary_parts) + "."

        return MetaCivilizationSimulationReport(
            transcendent_civilization_replay=transcendent_replay,
            constitutional_immortality=constitutional_immortality,
            meta_governance_future=meta_governance,
            civilization_inheritance=civilization_inheritance,
            long_horizon_continuity=long_horizon,
            sovereignty_survivability=sovereignty_stress,
            transcendence_resilience=transcendence_resilience,
            overall_simulation_score=overall_score,
            summary=summary,
        )
