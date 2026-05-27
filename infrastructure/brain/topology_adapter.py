"""infrastructure/brain/topology_adapter.py — AutonomousTopologyAdapter"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from infrastructure.brain.schemas import AutonomousTopologyAdaptation


class AutonomousTopologyAdapter:
    """Self-adapts infrastructure topology based on observed conditions."""

    def adapt(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze topology and return an adaptation result dict."""
        current = data.get("current_topology", {"nodes": 5, "connections": 10})
        triggers = data.get("triggers", [])

        if not triggers:
            triggers = ["load_imbalance", "latency_spike"]

        proposed = dict(current)
        nodes_to_add = 0
        nodes_to_remove = 0
        connections_to_reroute = 0

        if "load_imbalance" in triggers:
            proposed["nodes"] = current.get("nodes", 0) + 1
            proposed["connections"] = current.get("connections", 0) + 2
            nodes_to_add = 1
            connections_to_reroute = 2
        if "latency_spike" in triggers:
            connections_to_reroute += 1
            proposed["connections"] = proposed.get("connections", 0) + 1
        if "node_failure" in triggers:
            nodes_to_remove = 1
            proposed["nodes"] = max(1, proposed.get("nodes", 0) - 1)

        downtime = nodes_to_add * 30.0 + connections_to_reroute * 5.0
        rollback_plan = ["Restore previous topology configuration", "Validate health checks pass"]
        health_before = data.get("topology_health_before", 85.0)
        health_after = min(100.0, health_before + (10.0 if nodes_to_add > 0 else 0.0))

        return {
            "timestamp": datetime.utcnow(),
            "current_topology": current,
            "proposed_topology": proposed,
            "adaptation_triggers": triggers,
            "nodes_to_add": nodes_to_add,
            "nodes_to_remove": nodes_to_remove,
            "connections_to_reroute": connections_to_reroute,
            "estimated_downtime_seconds": downtime,
            "rollback_plan": rollback_plan,
            "adaptation_confidence": round(85.0 - (downtime * 0.5), 2),
            "topology_health_before": health_before,
            "topology_health_after": health_after,
        }

    def to_schema(self, result: dict[str, Any]) -> AutonomousTopologyAdaptation:
        """Convert an adaptation result dict to an AutonomousTopologyAdaptation schema."""
        return AutonomousTopologyAdaptation(**result)
