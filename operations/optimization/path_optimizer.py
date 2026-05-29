"""optimization/path_optimizer â?critical path analysis"""

from __future__ import annotations

import uuid

from operations.optimization.schemas import OrchestratorPathOpt


class OrchestratorPathOptimizer:
    """Analyzes orchestrator paths for optimization opportunities."""

    def analyze(
        self,
        path_name: str,
        steps: list[str],
    ) -> OrchestratorPathOpt:
        rid = f"path-opt-{uuid.uuid4().hex[:8]}"

        # Simple heuristic: remove redundant steps (same prefix patterns)
        seen: set[str] = set()
        optimized: list[str] = []
        for step in steps:
            key = step.lower().strip()
            if key not in seen:
                seen.add(key)
                optimized.append(step)

        removed = len(steps) - len(optimized)
        improvement = (removed / len(steps) * 100) if steps else 0.0

        return OrchestratorPathOpt(
            recommendation_id=rid,
            target=path_name,
            current_path=steps,
            recommended_path=optimized,
            removed_steps=removed,
            current_state=f"{len(steps)} steps",
            recommended_state=f"{len(optimized)} steps",
            expected_improvement_pct=round(improvement, 2),
            confidence=0.65,
        )
