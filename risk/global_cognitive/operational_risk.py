"""risk/global_cognitive/operational_risk — worldwide operational risk analysis across regions"""

from __future__ import annotations

import uuid

from risk.global_cognitive.schemas import WorldwideOperationalRisk


class WorldwideOperationalRiskAnalyzer:
    """Analyzes worldwide operational risk across sovereign regions."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        regions = data.get("regions", [])
        incidents_per_region = data.get("incidents_per_region", {})
        regulatory_actions = data.get("regulatory_actions", 0)
        infrastructure_age = data.get("infrastructure_age_years", 0)

        affected: list[str] = []
        breakdown: dict[str, float] = {}
        total_risk = 0.0

        for region in regions:
            incidents = incidents_per_region.get(region, 0)
            region_risk = min(100.0, incidents * 5.0 + regulatory_actions * 2.0 + infrastructure_age * 1.5)
            if region_risk > 0:
                affected.append(region)
            breakdown[region] = round(region_risk, 2)
            total_risk += region_risk

        sovereign_index = round(total_risk / max(len(regions), 1), 2)
        exposure = total_risk * 0.75

        categories: list[str] = []
        if regulatory_actions > 3:
            categories.append("regulatory")
        if infrastructure_age > 5:
            categories.append("infrastructure_aging")
        if any(v > 30 for v in breakdown.values()):
            categories.append("high_incident")

        return {
            "sovereign_risk_index": sovereign_index,
            "affected_regions": affected,
            "risk_categories": categories,
            "total_exposure_millions": round(exposure, 2),
            "regional_breakdown": breakdown,
        }

    def to_schema(self, result: dict) -> WorldwideOperationalRisk:
        return WorldwideOperationalRisk(
            risk_id=f"RGC-WOR-{uuid.uuid4().hex[:8]}",
            sovereign_risk_index=result["sovereign_risk_index"],
            affected_regions=result["affected_regions"],
            risk_categories=result["risk_categories"],
            total_exposure_millions=result["total_exposure_millions"],
            regional_breakdown=result["regional_breakdown"],
        )
