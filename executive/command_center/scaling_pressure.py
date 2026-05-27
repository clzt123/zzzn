"""executive/command_center/scaling_pressure — projected pressure calculator"""

from __future__ import annotations

import uuid

from executive.command_center.schemas import ScalingPressure


class ScalingPressureCalculator:
    """Calculates current and projected scaling pressure."""

    def calculate(
        self,
        service: str,
        current_load_pct: float = 0.0,
        trend_factor: float = 1.0,
    ) -> ScalingPressure:
        pressure_id = f"pressure-{uuid.uuid4().hex[:8]}"
        projected = min(100.0, current_load_pct * trend_factor)

        if projected > 80:
            recommendation = "Scale up immediately"
        elif projected > 60:
            recommendation = "Prepare to scale within 1 hour"
        elif projected > 40:
            recommendation = "Monitor closely"
        else:
            recommendation = "No action needed"

        return ScalingPressure(
            pressure_id=pressure_id,
            service=service,
            current_pressure=round(current_load_pct, 2),
            projected_pressure_24h=round(projected, 2),
            recommendation=recommendation,
        )
