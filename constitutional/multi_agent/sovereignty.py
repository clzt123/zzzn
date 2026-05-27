"""AgentSovereigntyBoundaryEnforcer — enforces sovereignty boundaries between agents."""
from __future__ import annotations

import hashlib
from typing import Any

from constitutional.multi_agent.schemas import AgentSovereigntyBoundary


class AgentSovereigntyBoundaryEnforcer:
    """Enforces sovereignty boundaries and detects intrusions between agents."""

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run sovereignty boundary enforcement on the provided data.

        Parameters
        ----------
        data : dict | None
            Expected keys: boundary_id, agent_identifier, sovereignty_domain,
            boundary_rules, intrusion_detected, sovereignty_violation_count,
            boundary_enforcement_level, cross_boundary_requests, boundary_hash

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            return {
                "boundary_id": "",
                "agent_identifier": "",
                "sovereignty_domain": "",
                "boundary_rules": [],
                "intrusion_detected": False,
                "sovereignty_violation_count": 0,
                "boundary_enforcement_level": 0.0,
                "cross_boundary_requests": 0,
                "boundary_hash": "",
            }

        agent_identifier: str = str(data.get("agent_identifier", ""))
        sovereignty_domain: str = str(data.get("sovereignty_domain", ""))
        boundary_rules: list[str] = list(data.get("boundary_rules", []))
        intrusion_detected: bool = bool(data.get("intrusion_detected", False))
        sovereignty_violation_count: int = int(data.get("sovereignty_violation_count", 0))
        boundary_enforcement_level: float = round(max(0.0, min(1.0, float(data.get("boundary_enforcement_level", 0.0)))), 4)
        cross_boundary_requests: int = int(data.get("cross_boundary_requests", 0))

        # Detect intrusion when violations exceed enforcement tolerance
        # Lower enforcement level + violations = potential intrusion
        if not intrusion_detected and sovereignty_violation_count > 0 and boundary_enforcement_level < 0.5:
            intrusion_detected = True

        # Generate deterministic hash from data content
        content = (
            agent_identifier
            + sovereignty_domain
            + ",".join(boundary_rules)
            + str(intrusion_detected)
            + str(sovereignty_violation_count)
            + str(boundary_enforcement_level)
            + str(cross_boundary_requests)
        )
        boundary_hash: str = hashlib.sha256(content.encode("utf-8")).hexdigest()

        return {
            "boundary_id": data.get("boundary_id", ""),
            "agent_identifier": agent_identifier,
            "sovereignty_domain": sovereignty_domain,
            "boundary_rules": boundary_rules,
            "intrusion_detected": intrusion_detected,
            "sovereignty_violation_count": sovereignty_violation_count,
            "boundary_enforcement_level": boundary_enforcement_level,
            "cross_boundary_requests": cross_boundary_requests,
            "boundary_hash": boundary_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> AgentSovereigntyBoundary:
        """Convert a result dict into an AgentSovereigntyBoundary model."""
        return AgentSovereigntyBoundary(**result)
