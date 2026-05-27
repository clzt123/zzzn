"""Civilization Command Engine — singleton orchestrator for all ECC analyses."""

from __future__ import annotations

import threading
from datetime import datetime
from typing import Any
from uuid import uuid4

from executive.civilization_command.entropy_heatmap import EcosystemEntropyHeatmapBuilder
from executive.civilization_command.evolution_readiness import (
    AutonomousEvolutionReadinessAnalyzer,
)
from executive.civilization_command.existential_dashboard import (
    ExistentialRiskDashboardBuilder,
)
from executive.civilization_command.intelligence_atlas import (
    SovereignIntelligenceAtlasBuilder,
)
from executive.civilization_command.posture_analyzer import CivilizationPostureAnalyzer
from executive.civilization_command.resilience_posture import (
    CivilizationResiliencePostureAnalyzer,
)
from executive.civilization_command.schemas import CivilizationCommandReport
from executive.civilization_command.stability_mapper import ConstitutionalStabilityMapper
from executive.civilization_command.treaty_matrix import GovernanceTreatyMatrixAnalyzer


class _ECCState:
    """Internal state holder for the singleton engine."""

    def __init__(self) -> None:
        self.posture_analyzer: CivilizationPostureAnalyzer = CivilizationPostureAnalyzer()
        self.atlas_builder: SovereignIntelligenceAtlasBuilder = SovereignIntelligenceAtlasBuilder()
        self.stability_mapper: ConstitutionalStabilityMapper = ConstitutionalStabilityMapper()
        self.entropy_builder: EcosystemEntropyHeatmapBuilder = EcosystemEntropyHeatmapBuilder()
        self.treaty_analyzer: GovernanceTreatyMatrixAnalyzer = GovernanceTreatyMatrixAnalyzer()
        self.existential_builder: ExistentialRiskDashboardBuilder = (
            ExistentialRiskDashboardBuilder()
        )
        self.resilience_analyzer: CivilizationResiliencePostureAnalyzer = (
            CivilizationResiliencePostureAnalyzer()
        )
        self.evolution_analyzer: AutonomousEvolutionReadinessAnalyzer = (
            AutonomousEvolutionReadinessAnalyzer()
        )


class CivilizationCommandEngine:
    """Singleton engine that composes all 8 analysis components.

    Thread-safe double-checked locking initialization.
    """

    _instance: CivilizationCommandEngine | None = None
    _lock: threading.Lock = threading.Lock()
    _state: _ECCState | None = None

    def __new__(cls) -> CivilizationCommandEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._state = _ECCState()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (primarily for testing)."""
        with cls._lock:
            cls._instance = None
            cls._state = None

    @staticmethod
    def _generate_report_id() -> str:
        """Generate a unique report ID in ECC-YYYYMMDD-HHMMSS-xxxxxxxx format."""
        now = datetime.utcnow()
        ts = now.strftime("%Y%m%d-%H%M%S")
        suffix = uuid4().hex[:8]
        return f"ECC-{ts}-{suffix}"

    def _compute_overall_score(self, report_data: dict[str, Any]) -> float:
        """Compute weighted overall civilization score from all sub-scores."""
        scores: dict[str, float] = {}

        posture = report_data.get("command_posture", {})
        if isinstance(posture, dict):
            stable = max(posture.get("stable_regions", 0), 0)
            degraded = max(posture.get("degraded_regions", 0), 0)
            critical = max(posture.get("critical_regions", 0), 0)
            total = stable + degraded + critical
            if total > 0:
                scores["posture"] = (stable / total) * 100.0
            else:
                scores["posture"] = 50.0
        else:
            scores["posture"] = 50.0

        atlas = report_data.get("intelligence_atlas", {})
        if isinstance(atlas, dict) and atlas:
            scores["atlas"] = float(atlas.get("atlas_completeness_pct", 50.0))
        else:
            scores["atlas"] = 50.0

        stability = report_data.get("stability_map", {})
        if isinstance(stability, dict) and stability:
            scores["stability"] = float(stability.get("overall_stability_score", 50.0))
        else:
            scores["stability"] = 50.0

        entropy = report_data.get("entropy_heatmap", {})
        if isinstance(entropy, dict):
            hs = float(entropy.get("heatmap_score", 50.0))
            scores["entropy"] = min(100.0, max(0.0, 100.0 - hs))
        else:
            scores["entropy"] = 50.0

        treaty = report_data.get("treaty_matrix", {})
        if isinstance(treaty, dict) and treaty:
            scores["treaty"] = float(treaty.get("treaty_compliance_pct", 50.0))
        else:
            scores["treaty"] = 50.0

        existential = report_data.get("existential_dashboard", {})
        if isinstance(existential, dict) and existential:
            scores["existential"] = float(existential.get("dashboard_score", 50.0))
        else:
            scores["existential"] = 50.0

        resilience = report_data.get("resilience_posture", {})
        if isinstance(resilience, dict) and resilience:
            scores["resilience"] = float(resilience.get("resilience_score", 50.0))
        else:
            scores["resilience"] = 50.0

        evolution = report_data.get("evolution_readiness", {})
        if isinstance(evolution, dict) and evolution:
            scores["evolution"] = float(evolution.get("readiness_score", 50.0))
        else:
            scores["evolution"] = 50.0

        weights = {
            "posture": 0.15,
            "atlas": 0.10,
            "stability": 0.15,
            "entropy": 0.10,
            "treaty": 0.10,
            "existential": 0.15,
            "resilience": 0.15,
            "evolution": 0.10,
        }

        overall = sum(scores[k] * weights.get(k, 0.0) for k in scores)
        return round(overall, 2)

    def _generate_summary(self, overall_score: float, report_data: dict[str, Any]) -> str:
        """Generate a human-readable summary string."""
        if overall_score >= 90:
            verdict = "Civilization command posture is excellent across all dimensions."
        elif overall_score >= 75:
            verdict = "Civilization command posture is strong with minor areas for attention."
        elif overall_score >= 50:
            verdict = "Civilization command posture is moderate; several dimensions require review."
        elif overall_score >= 25:
            verdict = "Civilization command posture is weak; significant intervention needed."
        else:
            verdict = "Civilization command posture is critical; immediate action required."

        parts: list[str] = [
            f"ECC Assessment Report generated at {datetime.utcnow().isoformat()}.",
            f"Overall civilization score: {overall_score:.2f}/100.",
            verdict,
        ]

        # Add counts when available
        posture = report_data.get("command_posture", {})
        if isinstance(posture, dict):
            sr = posture.get("stable_regions", 0)
            cr = posture.get("critical_regions", 0)
            parts.append(f"Regions — stable: {sr}, critical: {cr}.")

        return " ".join(parts)

    def assess(self, data: dict[str, Any] | None = None) -> CivilizationCommandReport:
        """Run full civilization command assessment.

        Args:
            data: Optional dict with keys: posture_data, atlas_data, stability_data,
                  entropy_data, treaty_data, existential_data, resilience_data,
                  evolution_data. If None, all components use defaults.

        Returns:
            CivilizationCommandReport with all sub-analyses populated.
        """
        if data is None:
            data = {}

        if self._state is None:
            with self._lock:
                if self._state is None:
                    self._state = _ECCState()

        state = self._state

        posture_result = state.posture_analyzer.to_schema(
            data.get("posture_data", {})
        )
        atlas_result = state.atlas_builder.to_schema(
            data.get("atlas_data", {})
        )
        stability_result = state.stability_mapper.to_schema(
            data.get("stability_data", {})
        )
        entropy_result = state.entropy_builder.to_schema(
            data.get("entropy_data", {})
        )
        treaty_result = state.treaty_analyzer.to_schema(
            data.get("treaty_data", {})
        )
        existential_result = state.existential_builder.to_schema(
            data.get("existential_data", {})
        )
        resilience_result = state.resilience_analyzer.to_schema(
            data.get("resilience_data", {})
        )
        evolution_result = state.evolution_analyzer.to_schema(
            data.get("evolution_data", {})
        )

        report_dict: dict[str, Any] = {
            "command_posture": posture_result.model_dump(),
            "intelligence_atlas": atlas_result.model_dump(),
            "stability_map": stability_result.model_dump(),
            "entropy_heatmap": entropy_result.model_dump(),
            "treaty_matrix": treaty_result.model_dump(),
            "existential_dashboard": existential_result.model_dump(),
            "resilience_posture": resilience_result.model_dump(),
            "evolution_readiness": evolution_result.model_dump(),
        }

        overall_score = self._compute_overall_score(report_dict)
        summary = self._generate_summary(overall_score, report_dict)

        return CivilizationCommandReport(
            report_id=self._generate_report_id(),
            command_posture=posture_result,
            intelligence_atlas=atlas_result,
            stability_map=stability_result,
            entropy_heatmap=entropy_result,
            treaty_matrix=treaty_result,
            existential_dashboard=existential_result,
            resilience_posture=resilience_result,
            evolution_readiness=evolution_result,
            overall_civilization_score=overall_score,
            summary=summary,
        )
