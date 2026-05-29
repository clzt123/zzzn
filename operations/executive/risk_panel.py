"""executive/risk_panel â?platform risk summary with trend arrows"""

from __future__ import annotations

from operations.executive.schemas import PlatformRiskSummary


class RiskPanelGenerator:
    """Generates platform risk summaries with trend analysis."""

    def generate(
        self,
        risk_scores: list[float] | None = None,
        top_risks: list[str] | None = None,
        mitigated_risks: list[str] | None = None,
    ) -> PlatformRiskSummary:
        scores = risk_scores or []

        if not scores:
            return PlatformRiskSummary(
                risk_level="low",
                trend="stable",
                risk_score=0.0,
                top_risks=top_risks or [],
                mitigated_risks=mitigated_risks or [],
            )

        current = scores[-1]
        trend = "stable"

        if len(scores) >= 2:
            if current > scores[-2] + 1.0:
                trend = "degrading"
            elif current < scores[-2] - 1.0:
                trend = "improving"

        if current <= 25.0:
            risk_level = "low"
        elif current <= 50.0:
            risk_level = "medium"
        elif current <= 75.0:
            risk_level = "high"
        else:
            risk_level = "critical"

        return PlatformRiskSummary(
            risk_level=risk_level,
            trend=trend,
            risk_score=round(current, 2),
            top_risks=top_risks or [],
            mitigated_risks=mitigated_risks or [],
        )
