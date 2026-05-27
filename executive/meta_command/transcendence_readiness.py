"""Autonomous Transcendence Readiness Analyzer — assesses readiness for autonomous transcendence."""

from __future__ import annotations

from typing import Any

from executive.meta_command.schemas import AutonomousTranscendenceReadiness


class AutonomousTranscendenceReadinessAnalyzer:
    """Analyzes readiness for autonomous transcendence across meta-civilizations."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze transcendence readiness data and return computed metrics.

        Args:
            data: Dict with optional keys: readiness_id, readiness_capabilities,
                  readiness_percentage, critical_readiness_gaps, readiness_trajectory.

        Returns:
            Dict with computed readiness metrics.
        """
        if data is None:
            data = {}

        readiness_id = data.get("readiness_id", None)
        readiness_capabilities: list[str] = list(
            data.get("readiness_capabilities", [])
        )
        readiness_percentage = float(data.get("readiness_percentage", 0.0))
        critical_readiness_gaps: list[str] = list(
            data.get("critical_readiness_gaps", [])
        )
        readiness_trajectory = str(data.get("readiness_trajectory", "STABLE"))

        # Auto-compute readiness percentage from capabilities count
        if "readiness_capabilities" in data:
            cap_count = len(readiness_capabilities)
            if cap_count > 0:
                readiness_percentage = min(100.0, cap_count * 10.0)

        # Auto-derive trajectory from readiness percentage
        if (
            ("readiness_percentage" in data or "readiness_capabilities" in data)
            and "readiness_trajectory" not in data
        ):
            rp = readiness_percentage
            if rp >= 80:
                readiness_trajectory = "ACCELERATING"
            elif rp >= 50:
                readiness_trajectory = "IMPROVING"
            elif rp >= 20:
                readiness_trajectory = "STABLE"
            else:
                readiness_trajectory = "CRITICAL"

        return {
            "readiness_id": readiness_id or "EMC-RDY-0001",
            "readiness_capabilities": readiness_capabilities,
            "readiness_percentage": round(readiness_percentage, 2),
            "critical_readiness_gaps": critical_readiness_gaps,
            "readiness_trajectory": readiness_trajectory,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> AutonomousTranscendenceReadiness:
        """Convert analysis result dict to an AutonomousTranscendenceReadiness schema.

        Args:
            data: Raw analysis data.

        Returns:
            AutonomousTranscendenceReadiness instance.
        """
        result = self.analyze(data)
        return AutonomousTranscendenceReadiness(**result)
