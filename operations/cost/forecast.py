"""operations/cost/forecast — linear regression token cost projection"""

from __future__ import annotations

import uuid

from operations.cost.schemas import TokenCostForecast


class TokenCostForecaster:
    """Projects token costs using linear regression on historical data."""

    def forecast(
        self,
        vendor: str,
        daily_costs: list[float] | None = None,
    ) -> TokenCostForecast:
        forecast_id = f"forecast-{uuid.uuid4().hex[:8]}"

        if not daily_costs or len(daily_costs) < 3:
            return TokenCostForecast(
                forecast_id=forecast_id,
                vendor=vendor,
                current_daily_cost=daily_costs[-1] if daily_costs else 0.0,
                trend="stable",
                confidence=0.3,
            )

        current = daily_costs[-1]
        n = len(daily_costs)
        x_mean = (n - 1) / 2.0
        y_mean = sum(daily_costs) / n

        numerator = sum((i - x_mean) * (daily_costs[i] - y_mean) for i in range(n))
        denominator = sum((i - x_mean) ** 2 for i in range(n))

        slope = numerator / denominator if denominator > 0 else 0.0

        projected_7d = current + slope * 7
        projected_monthly = current + slope * 30

        if slope > 0.001 * current:
            trend = "rising"
        elif slope < -0.001 * current:
            trend = "falling"
        else:
            trend = "stable"

        # Confidence based on data consistency (R² simplified)
        residuals = [daily_costs[i] - (y_mean + slope * (i - x_mean)) for i in range(n)]
        ss_res = sum(r * r for r in residuals)
        ss_tot = sum((c - y_mean) ** 2 for c in daily_costs)
        r_squared = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

        return TokenCostForecast(
            forecast_id=forecast_id,
            vendor=vendor,
            current_daily_cost=round(current, 4),
            projected_daily_cost_7d=round(max(0.0, projected_7d), 4),
            projected_monthly_cost=round(max(0.0, projected_monthly), 4),
            trend=trend,
            confidence=round(max(0.0, min(1.0, r_squared)), 4),
        )
