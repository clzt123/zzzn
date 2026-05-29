"""MultiAgentCoordinationEngine — coordinates multiple agents toward constitutional consensus."""
from __future__ import annotations

import hashlib
from typing import Any

from governance.constitutional.multi_agent.schemas import MultiAgentConstitutionalCoordination


class MultiAgentCoordinationEngine:
    """Coordinator for multi-agent constitutional decision-making with consensus tracking."""

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run coordination analysis on the provided data.

        Parameters
        ----------
        data : dict | None
            Expected keys: coordination_id, participating_agents, coordination_protocol,
            consensus_threshold, current_consensus_level, voting_round, deadlock_detected,
            coordination_effectiveness, coordination_hash

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            return {
                "coordination_id": "",
                "participating_agents": [],
                "coordination_protocol": "",
                "consensus_threshold": 0.0,
                "current_consensus_level": 0.0,
                "voting_round": 0,
                "deadlock_detected": False,
                "coordination_effectiveness": 0.0,
                "coordination_hash": "",
            }

        participating_agents: list[str] = list(data.get("participating_agents", []))
        coordination_protocol: str = str(data.get("coordination_protocol", ""))
        consensus_threshold: float = round(max(0.0, min(1.0, float(data.get("consensus_threshold", 0.0)))), 4)
        current_consensus_level: float = round(max(0.0, min(1.0, float(data.get("current_consensus_level", 0.0)))), 4)
        voting_round: int = int(data.get("voting_round", 0))
        deadlock_detected: bool = bool(data.get("deadlock_detected", False))
        coordination_effectiveness: float = round(max(0.0, min(1.0, float(data.get("coordination_effectiveness", 0.0)))), 4)

        # Detect deadlock when consensus level is below threshold after multiple voting rounds
        if not deadlock_detected and voting_round > 0 and current_consensus_level < consensus_threshold:
            deadlock_detected = True

        # Generate deterministic hash from data content
        content = (
            ",".join(sorted(participating_agents))
            + coordination_protocol
            + str(consensus_threshold)
            + str(current_consensus_level)
            + str(voting_round)
            + str(deadlock_detected)
            + str(coordination_effectiveness)
        )
        coordination_hash: str = hashlib.sha256(content.encode("utf-8")).hexdigest()

        return {
            "coordination_id": data.get("coordination_id", ""),
            "participating_agents": participating_agents,
            "coordination_protocol": coordination_protocol,
            "consensus_threshold": consensus_threshold,
            "current_consensus_level": current_consensus_level,
            "voting_round": voting_round,
            "deadlock_detected": deadlock_detected,
            "coordination_effectiveness": coordination_effectiveness,
            "coordination_hash": coordination_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> MultiAgentConstitutionalCoordination:
        """Convert a result dict into a MultiAgentConstitutionalCoordination model."""
        return MultiAgentConstitutionalCoordination(**result)
