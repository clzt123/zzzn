"""GlobalCascadingFailureModeler — models global cascading failure propagation and containment."""
from __future__ import annotations

import hashlib

from civilization.resilience.schemas import PREFIX, GlobalCascadingFailureModel


class GlobalCascadingFailureModeler:
    """Models cascading failure propagation across global interconnected systems."""

    def run(self, data: dict | None = None) -> dict:
        """Model cascading failure from provided data.

        Args:
            data: dict with optional keys: trigger_node, cascade_path_nodes,
                  failure_propagation_speed, containment_effectiveness,
                  recovery_time_estimate_days, critical_dependencies

        Returns:
            dict with modelled failure metrics
        """
        if data is None:
            data = {}

        trigger_node = data.get("trigger_node", "")
        cascade_path_nodes = data.get("cascade_path_nodes", [])
        recovery_time_estimate_days = data.get("recovery_time_estimate_days", 0)
        critical_dependencies = data.get("critical_dependencies", [])

        failure_propagation_speed = data.get("failure_propagation_speed", 0.0)
        containment_effectiveness = data.get("containment_effectiveness", 0.0)

        # Clamp to [0, 1]
        failure_propagation_speed = max(0.0, min(1.0, float(failure_propagation_speed)))
        containment_effectiveness = max(0.0, min(1.0, float(containment_effectiveness)))

        # Systemic risk: speed * (1 - containment) weighted
        systemic_risk_score = round(
            failure_propagation_speed * (1.0 - containment_effectiveness), 4
        )
        systemic_risk_score = max(0.0, min(1.0, systemic_risk_score))

        # Deterministic hash from data content only
        hash_content = (
            f"{trigger_node}|"
            f"{'|'.join(sorted(cascade_path_nodes))}|"
            f"{failure_propagation_speed:.4f}|{containment_effectiveness:.4f}|"
            f"{recovery_time_estimate_days}|"
            f"{'|'.join(sorted(critical_dependencies))}"
        )
        model_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "trigger_node": trigger_node,
            "cascade_path_nodes": cascade_path_nodes,
            "failure_propagation_speed": failure_propagation_speed,
            "containment_effectiveness": containment_effectiveness,
            "systemic_risk_score": systemic_risk_score,
            "recovery_time_estimate_days": recovery_time_estimate_days,
            "critical_dependencies": critical_dependencies,
            "model_hash": model_hash,
        }

    def to_schema(self, result: dict) -> GlobalCascadingFailureModel:
        """Convert result dict to GlobalCascadingFailureModel schema."""
        return GlobalCascadingFailureModel(
            trigger_node=result.get("trigger_node", ""),
            cascade_path_nodes=result.get("cascade_path_nodes", []),
            failure_propagation_speed=result.get("failure_propagation_speed", 0.0),
            containment_effectiveness=result.get("containment_effectiveness", 0.0),
            systemic_risk_score=result.get("systemic_risk_score", 0.0),
            recovery_time_estimate_days=result.get("recovery_time_estimate_days", 0),
            critical_dependencies=result.get("critical_dependencies", []),
            model_hash=result.get("model_hash", ""),
        )
