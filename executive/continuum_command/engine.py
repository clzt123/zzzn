"""Continuum Command Engine -- singleton orchestrator for all ECCX analyses."""

from __future__ import annotations

import threading
from datetime import datetime
from typing import Any
from uuid import uuid4

from executive.continuum_command.command_center import ContinuumCommandCenterAnalyzer
from executive.continuum_command.continuity_atlas import (
    CivilizationContinuityAtlasBuilder,
)
from executive.continuum_command.continuity_readiness import (
    AutonomousContinuityReadinessAnalyzer,
)
from executive.continuum_command.coordination_map import (
    SupraIntelligenceCoordinationMapBuilder,
)
from executive.continuum_command.evolution_topology import (
    ConstitutionalEvolutionTopologyMapper,
)
from executive.continuum_command.existential_heatmap import (
    ExistentialGovernanceHeatmapBuilder,
)
from executive.continuum_command.resilience_posture import (
    LongHorizonResiliencePostureAnalyzer,
)
from executive.continuum_command.schemas import ContinuumCommandReport
from executive.continuum_command.survivability_dashboard import (
    EcosystemSurvivabilityDashboardBuilder,
)


class _ECCXState:
    """Internal state holder for the singleton continuum command engine."""

    def __init__(self) -> None:
        self.command_center_analyzer: ContinuumCommandCenterAnalyzer = (
            ContinuumCommandCenterAnalyzer()
        )
        self.continuity_atlas_builder: CivilizationContinuityAtlasBuilder = (
            CivilizationContinuityAtlasBuilder()
        )
        self.existential_heatmap_builder: ExistentialGovernanceHeatmapBuilder = (
            ExistentialGovernanceHeatmapBuilder()
        )
        self.survivability_dashboard_builder: EcosystemSurvivabilityDashboardBuilder = (
            EcosystemSurvivabilityDashboardBuilder()
        )
        self.evolution_topology_mapper: ConstitutionalEvolutionTopologyMapper = (
            ConstitutionalEvolutionTopologyMapper()
        )
        self.coordination_map_builder: SupraIntelligenceCoordinationMapBuilder = (
            SupraIntelligenceCoordinationMapBuilder()
        )
        self.resilience_posture_analyzer: LongHorizonResiliencePostureAnalyzer = (
            LongHorizonResiliencePostureAnalyzer()
        )
        self.continuity_readiness_analyzer: AutonomousContinuityReadinessAnalyzer = (
            AutonomousContinuityReadinessAnalyzer()
        )


class ContinuumCommandEngine:
    """Singleton engine that composes all 8 continuum command analysis components.

    Thread-safe double-checked locking initialization.

    PREFIX = "ECCX"
    """

    PREFIX: str = "ECCX"

    _instance: ContinuumCommandEngine | None = None
    _lock: threading.Lock = threading.Lock()
    _state: _ECCXState | None = None

    def __new__(cls) -> ContinuumCommandEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._state = _ECCXState()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (primarily for testing)."""
        with cls._lock:
            cls._instance = None
            cls._state = None

    @staticmethod
    def _generate_report_id() -> str:
        """Generate a unique report ID in ECCX-YYYYMMDD-HHMMSS-xxxxxxxx format."""
        prefix = "ECCX"
        now = datetime.utcnow()
        ts = now.strftime("%Y%m%d-%H%M%S")
        suffix = uuid4().hex[:8]
        return f"{prefix}-{ts}-{suffix}"

    def _compute_overall_score(self, report_data: dict[str, Any]) -> float:
        """Compute weighted overall continuum command score from all sub-scores."""
        scores: dict[str, float] = {}

        # Command center contribution
        cmd = report_data.get("command_center", {})
        if isinstance(cmd, dict):
            regions = max(cmd.get("active_continuum_regions", 0), 0)
            scores["command"] = min(100.0, regions * 2.0)
        else:
            scores["command"] = 50.0

        # Continuity atlas contribution
        atlas = report_data.get("continuity_atlas", {})
        if isinstance(atlas, dict) and atlas:
            scores["atlas"] = float(atlas.get("atlas_health", 50.0))
        else:
            scores["atlas"] = 50.0

        # Existential heatmap contribution
        heatmap = report_data.get("existential_heatmap", {})
        if isinstance(heatmap, dict) and heatmap:
            scores["heatmap"] = float(heatmap.get("heatmap_coverage", 50.0))
        else:
            scores["heatmap"] = 50.0

        # Survivability dashboard contribution
        dashboard = report_data.get("survivability_dashboard", {})
        if isinstance(dashboard, dict) and dashboard:
            scores["survivability"] = float(dashboard.get("dashboard_score", 50.0))
        else:
            scores["survivability"] = 50.0

        # Evolution topology contribution
        topology = report_data.get("evolution_topology", {})
        if isinstance(topology, dict) and topology:
            scores["topology"] = float(topology.get("topology_coherence", 50.0))
        else:
            scores["topology"] = 50.0

        # Coordination map contribution
        coord = report_data.get("coordination_map", {})
        if isinstance(coord, dict) and coord:
            sync_val = float(coord.get("sync_health", 50.0))
            res_val = float(coord.get("map_resolution", 50.0))
            scores["coordination"] = (sync_val + res_val) / 2.0
        else:
            scores["coordination"] = 50.0

        # Resilience posture contribution
        resilience = report_data.get("resilience_posture", {})
        if isinstance(resilience, dict) and resilience:
            scores["resilience"] = float(
                resilience.get("long_term_resilience", 50.0)
            )
        else:
            scores["resilience"] = 50.0

        # Continuity readiness contribution
        readiness = report_data.get("continuity_readiness", {})
        if isinstance(readiness, dict) and readiness:
            scores["readiness"] = float(readiness.get("readiness_percentage", 50.0))
        else:
            scores["readiness"] = 50.0

        weights = {
            "command": 0.15,
            "atlas": 0.10,
            "heatmap": 0.125,
            "survivability": 0.125,
            "topology": 0.10,
            "coordination": 0.15,
            "resilience": 0.125,
            "readiness": 0.125,
        }

        overall = sum(scores[k] * weights.get(k, 0.0) for k in scores)
        return round(overall, 2)

    def _generate_summary(
        self, overall_score: float, report_data: dict[str, Any]
    ) -> str:
        """Generate a human-readable summary string.

        Args:
            overall_score: The computed overall continuum command score.
            report_data: The raw report data dict.

        Returns:
            A human-readable summary of the assessment.
        """
        if overall_score >= 90:
            verdict = (
                "Continuum command posture is exceptional across all interstellar "
                "dimensions. Autonomous continuity readiness is outstanding."
            )
        elif overall_score >= 75:
            verdict = (
                "Continuum command posture is strong with minor areas for "
                "interstellar optimization."
            )
        elif overall_score >= 50:
            verdict = (
                "Continuum command posture is moderate; several interstellar "
                "dimensions require review and enhancement."
            )
        elif overall_score >= 25:
            verdict = (
                "Continuum command posture is weak; significant interstellar "
                "intervention and remediation needed."
            )
        else:
            verdict = (
                "Continuum command posture is critical; immediate interstellar "
                "action required across all dimensions."
            )

        parts: list[str] = [
            f"ECCX Assessment Report generated at {datetime.utcnow().isoformat()}.",
            f"Overall continuum command score: {overall_score:.2f}/100.",
            verdict,
        ]

        # Add contextual counts when available
        cmd = report_data.get("command_center", {})
        if isinstance(cmd, dict):
            regions = cmd.get("active_continuum_regions", 0)
            status = cmd.get("command_status", "STANDBY")
            parts.append(
                f"Active continuum regions: {regions}, status: {status}."
            )

        atlas = report_data.get("continuity_atlas", {})
        if isinstance(atlas, dict):
            civs = atlas.get("mapped_civilizations", 0)
            paths = len(atlas.get("continuity_paths", [])) if isinstance(atlas.get("continuity_paths"), list) else 0
            parts.append(f"Mapped civilizations: {civs}, continuity paths: {paths}.")

        return " ".join(parts)

    def assess(
        self, data: dict[str, Any] | None = None
    ) -> ContinuumCommandReport:
        """Run full continuum command assessment across all 8 dimensions.

        Args:
            data: Optional dict with keys: command_center_data, continuity_atlas_data,
                  existential_heatmap_data, survivability_dashboard_data,
                  evolution_topology_data, coordination_map_data,
                  resilience_posture_data, continuity_readiness_data.
                  If None, all components use defaults.

        Returns:
            ContinuumCommandReport with all sub-analyses populated.
        """
        if data is None:
            data = {}

        if self._state is None:
            with self._lock:
                if self._state is None:
                    self._state = _ECCXState()

        state = self._state

        command_result = state.command_center_analyzer.to_schema(
            data.get("command_center_data")
        )
        atlas_result = state.continuity_atlas_builder.to_schema(
            data.get("continuity_atlas_data")
        )
        heatmap_result = state.existential_heatmap_builder.to_schema(
            data.get("existential_heatmap_data")
        )
        dashboard_result = state.survivability_dashboard_builder.to_schema(
            data.get("survivability_dashboard_data")
        )
        topology_result = state.evolution_topology_mapper.to_schema(
            data.get("evolution_topology_data")
        )
        coordination_result = state.coordination_map_builder.to_schema(
            data.get("coordination_map_data")
        )
        resilience_result = state.resilience_posture_analyzer.to_schema(
            data.get("resilience_posture_data")
        )
        readiness_result = state.continuity_readiness_analyzer.to_schema(
            data.get("continuity_readiness_data")
        )

        report_dict: dict[str, Any] = {
            "command_center": command_result.model_dump(),
            "continuity_atlas": atlas_result.model_dump(),
            "existential_heatmap": heatmap_result.model_dump(),
            "survivability_dashboard": dashboard_result.model_dump(),
            "evolution_topology": topology_result.model_dump(),
            "coordination_map": coordination_result.model_dump(),
            "resilience_posture": resilience_result.model_dump(),
            "continuity_readiness": readiness_result.model_dump(),
        }

        overall_score = self._compute_overall_score(report_dict)
        summary = self._generate_summary(overall_score, report_dict)

        return ContinuumCommandReport(
            report_id=self._generate_report_id(),
            command_center=command_result,
            continuity_atlas=atlas_result,
            existential_heatmap=heatmap_result,
            survivability_dashboard=dashboard_result,
            evolution_topology=topology_result,
            coordination_map=coordination_result,
            resilience_posture=resilience_result,
            continuity_readiness=readiness_result,
            overall_continuum_command_score=overall_score,
            summary=summary,
        )
