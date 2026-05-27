"""Meta-Command Engine — singleton orchestrator for all 8 EMC analysis components."""

from __future__ import annotations

import hashlib
import threading
from datetime import datetime
from typing import Any
from uuid import uuid4

from executive.meta_command.civilization_posture import (
    LongHorizonCivilizationPostureAnalyzer,
)
from executive.meta_command.coherence_heatmap import CivilizationCoherenceHeatmapBuilder
from executive.meta_command.command_center import MetaCivilizationCommandCenterAnalyzer
from executive.meta_command.governance_atlas import TranscendentGovernanceAtlasBuilder
from executive.meta_command.immortality_topology import (
    ConstitutionalImmortalityTopologyMapper,
)
from executive.meta_command.schemas import MetaCommandReport
from executive.meta_command.survivability_matrix import (
    ExistentialSurvivabilityMatrixBuilder,
)
from executive.meta_command.transcendence_dashboard import (
    EcosystemTranscendenceDashboardBuilder,
)
from executive.meta_command.transcendence_readiness import (
    AutonomousTranscendenceReadinessAnalyzer,
)

PREFIX: str = "EMC"


class _EMCState:
    """Internal state holder for the singleton engine."""

    def __init__(self) -> None:
        self.command_center: MetaCivilizationCommandCenterAnalyzer = (
            MetaCivilizationCommandCenterAnalyzer()
        )
        self.governance_atlas: TranscendentGovernanceAtlasBuilder = (
            TranscendentGovernanceAtlasBuilder()
        )
        self.coherence_heatmap: CivilizationCoherenceHeatmapBuilder = (
            CivilizationCoherenceHeatmapBuilder()
        )
        self.immortality_topology: ConstitutionalImmortalityTopologyMapper = (
            ConstitutionalImmortalityTopologyMapper()
        )
        self.transcendence_dashboard: EcosystemTranscendenceDashboardBuilder = (
            EcosystemTranscendenceDashboardBuilder()
        )
        self.survivability_matrix: ExistentialSurvivabilityMatrixBuilder = (
            ExistentialSurvivabilityMatrixBuilder()
        )
        self.transcendence_readiness: AutonomousTranscendenceReadinessAnalyzer = (
            AutonomousTranscendenceReadinessAnalyzer()
        )
        self.civilization_posture: LongHorizonCivilizationPostureAnalyzer = (
            LongHorizonCivilizationPostureAnalyzer()
        )


class MetaCommandEngine:
    """Singleton engine that composes all 8 meta-command analysis components.

    Thread-safe double-checked locking initialization.
    """

    _instance: MetaCommandEngine | None = None
    _lock: threading.Lock = threading.Lock()
    _state: _EMCState | None = None

    def __new__(cls) -> MetaCommandEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._state = _EMCState()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (primarily for testing)."""
        with cls._lock:
            cls._instance = None
            cls._state = None

    @staticmethod
    def _generate_report_id() -> str:
        """Generate a unique report ID in EMC-YYYYMMDD-HHMMSS-xxxxxxxx format."""
        now = datetime.utcnow()
        ts = now.strftime("%Y%m%d-%H%M%S")
        suffix = uuid4().hex[:8]
        return f"{PREFIX}-{ts}-{suffix}"

    @staticmethod
    def _hash_id(report_id: str) -> str:
        """Hash the report ID using SHA-256."""
        return hashlib.sha256(report_id.encode()).hexdigest()[:16]

    def _compute_overall_score(self, report_data: dict[str, Any]) -> float:
        """Compute weighted overall meta-command score from all sub-analyses."""
        scores: dict[str, float] = {}

        cc = report_data.get("command_center", {})
        if isinstance(cc, dict):
            regions = max(cc.get("active_meta_regions", 0), 0)
            scores["command"] = min(100.0, regions * 10.0)
        else:
            scores["command"] = 50.0

        atlas = report_data.get("governance_atlas", {})
        if isinstance(atlas, dict):
            scores["atlas"] = float(atlas.get("atlas_coverage_score", 50.0))
        else:
            scores["atlas"] = 50.0

        heatmap = report_data.get("coherence_heatmap", {})
        if isinstance(heatmap, dict) and heatmap:
            res = float(heatmap.get("heatmap_resolution", 50.0))
            scores["coherence"] = min(100.0, res)
        else:
            scores["coherence"] = 50.0

        topo = report_data.get("immortality_topology", {})
        if isinstance(topo, dict) and topo:
            scores["topology"] = float(topo.get("topology_health", 50.0))
        else:
            scores["topology"] = 50.0

        dash = report_data.get("transcendence_dashboard", {})
        if isinstance(dash, dict) and dash:
            scores["transcendence"] = float(dash.get("dashboard_completeness", 50.0))
        else:
            scores["transcendence"] = 50.0

        matrix = report_data.get("survivability_matrix", {})
        if isinstance(matrix, dict) and matrix:
            scores["survivability"] = float(matrix.get("overall_survivability", 50.0))
        else:
            scores["survivability"] = 50.0

        readiness = report_data.get("transcendence_readiness", {})
        if isinstance(readiness, dict) and readiness:
            scores["readiness"] = float(readiness.get("readiness_percentage", 50.0))
        else:
            scores["readiness"] = 50.0

        posture = report_data.get("civilization_posture", {})
        if isinstance(posture, dict) and posture:
            scores["posture"] = float(posture.get("long_term_stability", 50.0))
        else:
            scores["posture"] = 50.0

        # Equal weights for all 8 dimensions
        weight = 1.0 / 8.0
        overall = sum(scores[k] * weight for k in scores)
        return round(overall, 2)

    def _generate_summary(
        self, overall_score: float, report_data: dict[str, Any]
    ) -> str:
        """Generate a human-readable summary string."""
        if overall_score >= 90:
            verdict = (
                "Meta-command posture is exceptional across all eight dimensions."
            )
        elif overall_score >= 75:
            verdict = (
                "Meta-command posture is strong with minor areas for attention."
            )
        elif overall_score >= 50:
            verdict = (
                "Meta-command posture is moderate; several dimensions require review."
            )
        elif overall_score >= 25:
            verdict = (
                "Meta-command posture is weak; significant intervention needed."
            )
        else:
            verdict = (
                "Meta-command posture is critical; immediate action required."
            )

        parts: list[str] = [
            f"EMC Meta-Command Assessment generated at {datetime.utcnow().isoformat()}.",
            f"Overall meta-command score: {overall_score:.2f}/100.",
            verdict,
        ]

        return " ".join(parts)

    def assess(self, data: dict[str, Any] | None = None) -> MetaCommandReport:
        """Run full meta-command assessment.

        Args:
            data: Optional dict with keys: command_data, atlas_data, coherence_data,
                  topology_data, dashboard_data, matrix_data, readiness_data,
                  posture_data. If None, all components use defaults.

        Returns:
            MetaCommandReport with all sub-analyses populated.
        """
        if data is None:
            data = {}

        if self._state is None:
            with self._lock:
                if self._state is None:
                    self._state = _EMCState()

        state = self._state

        command_result = state.command_center.to_schema(
            data.get("command_data", {})
        )
        atlas_result = state.governance_atlas.to_schema(
            data.get("atlas_data", {})
        )
        coherence_result = state.coherence_heatmap.to_schema(
            data.get("coherence_data", {})
        )
        topology_result = state.immortality_topology.to_schema(
            data.get("topology_data", {})
        )
        dashboard_result = state.transcendence_dashboard.to_schema(
            data.get("dashboard_data", {})
        )
        matrix_result = state.survivability_matrix.to_schema(
            data.get("matrix_data", {})
        )
        readiness_result = state.transcendence_readiness.to_schema(
            data.get("readiness_data", {})
        )
        posture_result = state.civilization_posture.to_schema(
            data.get("posture_data", {})
        )

        report_dict: dict[str, Any] = {
            "command_center": command_result.model_dump(),
            "governance_atlas": atlas_result.model_dump(),
            "coherence_heatmap": coherence_result.model_dump(),
            "immortality_topology": topology_result.model_dump(),
            "transcendence_dashboard": dashboard_result.model_dump(),
            "survivability_matrix": matrix_result.model_dump(),
            "transcendence_readiness": readiness_result.model_dump(),
            "civilization_posture": posture_result.model_dump(),
        }

        overall_score = self._compute_overall_score(report_dict)
        summary = self._generate_summary(overall_score, report_dict)

        return MetaCommandReport(
            report_id=self._generate_report_id(),
            command_center=command_result,
            governance_atlas=atlas_result,
            coherence_heatmap=coherence_result,
            immortality_topology=topology_result,
            transcendence_dashboard=dashboard_result,
            survivability_matrix=matrix_result,
            transcendence_readiness=readiness_result,
            civilization_posture=posture_result,
            overall_meta_command_score=overall_score,
            summary=summary,
        )
