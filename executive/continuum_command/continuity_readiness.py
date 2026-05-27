"""Autonomous Continuity Readiness Analyzer -- evaluates autonomous operation readiness."""

from __future__ import annotations

import hashlib
from typing import Any
from uuid import uuid4

from executive.continuum_command.schemas import AutonomousContinuityReadiness


class AutonomousContinuityReadinessAnalyzer:
    """Analyzes autonomous continuity readiness including capabilities and gaps."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze continuity readiness data and return computed metrics.

        Args:
            data: Dict with optional keys: readiness_id, autonomous_capabilities,
                  readiness_percentage, critical_gaps, readiness_trajectory.

        Returns:
            Dict with computed readiness metrics.
        """
        if data is None:
            data = {}

        readiness_id = str(data.get("readiness_id", f"ECCX-ACR-{uuid4().hex[:8]}"))
        autonomous_capabilities: list[str] = list(
            data.get("autonomous_capabilities", [])
        )
        readiness_pct = float(data.get("readiness_percentage", 0.0))
        critical_gaps: list[str] = list(data.get("critical_gaps", []))
        readiness_trajectory = str(data.get("readiness_trajectory", "STABLE"))

        # Compute readiness percentage from capabilities
        if len(autonomous_capabilities) > 0 and readiness_pct == 0.0:
            total = len(autonomous_capabilities) + len(critical_gaps)
            if total > 0:
                readiness_pct = (
                    len(autonomous_capabilities) / total
                ) * 100.0
            else:
                readiness_pct = len(autonomous_capabilities) * 10.0
        elif len(autonomous_capabilities) == 0:
            readiness_pct = max(readiness_pct, 0.0)

        # Determine readiness trajectory
        if readiness_pct >= 80:
            readiness_trajectory = "ACCELERATING"
        elif readiness_pct >= 60:
            readiness_trajectory = "IMPROVING"
        elif readiness_pct >= 40:
            readiness_trajectory = "STABLE"
        elif readiness_pct >= 20:
            readiness_trajectory = "DECLINING"
        else:
            readiness_trajectory = "CRITICAL"

        readiness_pct = min(100.0, max(0.0, readiness_pct))

        # Compute integrity hash
        payload = (
            f"{readiness_id}:{len(autonomous_capabilities)}:"
            f"{readiness_pct:.2f}:{len(critical_gaps)}:{readiness_trajectory}"
        )
        read_hash = hashlib.sha256(payload.encode()).hexdigest()

        return {
            "readiness_id": readiness_id,
            "autonomous_capabilities": autonomous_capabilities,
            "readiness_percentage": round(readiness_pct, 2),
            "critical_gaps": critical_gaps,
            "readiness_trajectory": readiness_trajectory,
            "readiness_hash": read_hash,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> AutonomousContinuityReadiness:
        """Convert analysis result dict to an AutonomousContinuityReadiness schema.

        Args:
            data: Raw analysis data.

        Returns:
            AutonomousContinuityReadiness instance.
        """
        if data is None:
            data = {}
        result = self.analyze(data)
        schema_fields = {
            "readiness_id": result["readiness_id"],
            "autonomous_capabilities": result["autonomous_capabilities"],
            "readiness_percentage": result["readiness_percentage"],
            "critical_gaps": result["critical_gaps"],
            "readiness_trajectory": result["readiness_trajectory"],
        }
        return AutonomousContinuityReadiness(**schema_fields)
