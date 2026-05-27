"""operations/cost/idle_detection — idle GPU/CPU detection"""

from __future__ import annotations

import uuid
from typing import Literal

from operations.cost.schemas import IdleResourceDetection


class IdleResourceDetector:
    """Detects idle resources and estimates monthly waste."""

    def detect(
        self,
        resource_type: Literal["gpu", "cpu", "memory", "disk"],
        resource_id: str,
        utilization_pct: float,
        idle_threshold_pct: float = 10.0,
        monthly_cost: float = 0.0,
    ) -> IdleResourceDetection:
        detection_id = f"idle-{uuid.uuid4().hex[:8]}"
        is_idle = utilization_pct < idle_threshold_pct
        waste = monthly_cost if is_idle else 0.0

        return IdleResourceDetection(
            detection_id=detection_id,
            resource_type=resource_type,
            resource_id=resource_id,
            utilization_pct=round(utilization_pct, 2),
            idle_threshold_pct=idle_threshold_pct,
            is_idle=is_idle,
            estimated_monthly_waste=round(waste, 2),
        )

    def detect_all(
        self,
        resources: list[dict],
        idle_threshold_pct: float = 10.0,
    ) -> list[IdleResourceDetection]:
        results: list[IdleResourceDetection] = []
        for r in resources:
            results.append(
                self.detect(
                    resource_type=r.get("type", "cpu"),
                    resource_id=r.get("id", f"res-{len(results)}"),
                    utilization_pct=r.get("utilization_pct", 0.0),
                    idle_threshold_pct=idle_threshold_pct,
                    monthly_cost=r.get("monthly_cost", 0.0),
                )
            )
        return results

    def total_waste(self, detections: list[IdleResourceDetection]) -> float:
        return sum(d.estimated_monthly_waste for d in detections if d.is_idle)
