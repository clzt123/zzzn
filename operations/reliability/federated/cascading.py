"""cascading â?cascading failure prediction"""

from __future__ import annotations

from operations.reliability.federated.schemas import CascadingFailurePrediction


class CascadingFailurePredictor:
    """Predicts cascading failures across a dependency graph."""

    def predict(
        self,
        trigger_region: str,
        dependency_graph: dict[str, list[str]],
        failure_prob: float = 0.5,
    ) -> CascadingFailurePrediction:
        cascade_path: list[str] = [trigger_region]
        visited: set[str] = {trigger_region}

        self._dfs(trigger_region, dependency_graph, visited, cascade_path)

        # Cascade probability degrades with path length
        if len(cascade_path) > 1:
            cascade_probability = failure_prob ** (1.0 / max(1, len(cascade_path) - 1))
        else:
            cascade_probability = failure_prob if trigger_region in dependency_graph else 0.0

        cascade_probability = max(0.0, min(1.0, cascade_probability))

        # Estimate time to cascade: roughly based on path length
        estimated_time = (len(cascade_path) - 1) * 30  # 30 seconds per hop

        mitigation_actions = self.suggest_mitigations_for_path(cascade_path)

        return CascadingFailurePrediction(
            trigger_region=trigger_region,
            predicted_cascade_path=cascade_path,
            cascade_probability=round(cascade_probability, 4),
            estimated_time_to_cascade_seconds=estimated_time,
            mitigation_actions=mitigation_actions,
        )

    def _dfs(
        self,
        current: str,
        graph: dict[str, list[str]],
        visited: set[str],
        path: list[str],
    ) -> None:
        if current not in graph:
            return
        for neighbor in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                path.append(neighbor)
                self._dfs(neighbor, graph, visited, path)

    @staticmethod
    def suggest_mitigations(prediction: CascadingFailurePrediction) -> list[str]:
        return CascadingFailurePredictor.suggest_mitigations_for_path(
            prediction.predicted_cascade_path
        )

    @staticmethod
    def suggest_mitigations_for_path(cascade_path: list[str]) -> list[str]:
        mitigations: list[str] = []
        if not cascade_path:
            return mitigations

        mitigations.append(
            f"Isolate trigger region: {cascade_path[0]}"
        )
        if len(cascade_path) > 1:
            mitigations.append(
                f"Enable circuit breakers for downstream regions: {', '.join(cascade_path[1:])}"
            )
            mitigations.append(
                "Activate cross-region failover mechanisms"
            )
        mitigations.append(
            "Monitor resource saturation across all affected regions"
        )
        mitigations.append(
            "Notify SRE teams for manual intervention readiness"
        )
        return mitigations
