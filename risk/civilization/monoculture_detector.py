"""risk/civilization/monoculture_detector — intelligence monoculture and diversity deficit detection"""

from __future__ import annotations

import uuid

from risk.civilization.schemas import IntelligenceMonocultureDetection

PREFIX = "RCV"


class IntelligenceMonocultureDetector:
    """Analyzes model diversity across domains to detect intelligence monoculture risk."""

    def detect(self, data: dict | None = None) -> dict:
        data = data or {}

        models = data.get("models", [])
        domains = data.get("domains", [])
        diversity_score = data.get("diversity_score", 100.0)

        if isinstance(models, list):
            num_models = len(models)
        elif isinstance(models, int):
            num_models = models
        else:
            num_models = 0

        # Diversity deficit: lower score = higher deficit
        diversity_deficit = max(0.0, min(100.0, round(100.0 - float(diversity_score), 2)))

        # Monoculture risk level
        if diversity_deficit > 70:
            risk = "critical"
        elif diversity_deficit > 40:
            risk = "high"
        elif diversity_deficit > 15:
            risk = "medium"
        else:
            risk = "low"

        # Affected domains
        affected: list[str] = []
        if isinstance(domains, list):
            affected = [str(d) for d in domains if d]
        elif isinstance(domains, dict):
            affected = [k for k, v in domains.items() if isinstance(v, (int, float)) and v > 20.0]

        # Corrective actions
        actions: list[str] = []
        if diversity_deficit > 40:
            actions.append("Introduce alternative model architectures")
            actions.append("Increase cross-domain model diversity")
        if diversity_deficit > 15:
            actions.append("Conduct model diversity audit")
        if num_models < 3:
            actions.append("Expand model portfolio")

        return {
            "analyzed_models": num_models,
            "diversity_deficit_pct": diversity_deficit,
            "monoculture_risk": risk,
            "affected_domains": affected,
            "corrective_actions": actions,
        }

    def to_schema(self, result: dict) -> IntelligenceMonocultureDetection:
        return IntelligenceMonocultureDetection(
            monoculture_id=f"{PREFIX}-IMD-{uuid.uuid4().hex[:8]}",
            analyzed_models=result["analyzed_models"],
            diversity_deficit_pct=result["diversity_deficit_pct"],
            monoculture_risk=result["monoculture_risk"],
            affected_domains=result["affected_domains"],
            corrective_actions=result["corrective_actions"],
        )
