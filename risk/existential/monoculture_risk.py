"""risk/existential/monoculture_risk — ecosystem monoculture risk analysis"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.existential.schemas import EcosystemMonocultureRisk

PREFIX = "REX"


class EcosystemMonocultureRiskAnalyzer:
    """Analyzes ecosystem monoculture risk, diversity index, and mitigation options."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        dominant_type = str(data.get("dominant_type", "unknown"))
        diversity_inputs = data.get("diversity_scores", [])
        mitigation_inputs = data.get("mitigations", [])

        # Compute diversity index: inverse Shannon-like metric
        if isinstance(diversity_inputs, list) and diversity_inputs:
            valid_scores = [float(s) for s in diversity_inputs if isinstance(s, (int, float))]
            if valid_scores:
                total = sum(valid_scores)
                if total > 0:
                    proportions = [s / total for s in valid_scores]
                    diversity_index = round(max(0.0, min(1.0, 1.0 - max(proportions))), 4)
                else:
                    diversity_index = 0.0
            else:
                diversity_index = 0.0
        else:
            diversity_index = float(data.get("diversity_index", 0.0))

        # Monoculture vulnerability: inversely proportional to diversity
        monoculture_vulnerability = round(max(0.0, min(100.0, (1.0 - diversity_index) * 100.0)), 2)

        # Mitigation options
        mitigation_options: list[str] = []
        if isinstance(mitigation_inputs, list):
            mitigation_options = [str(m) for m in mitigation_inputs if m]

        # Default mitigations if none provided and vulnerability is high
        if not mitigation_options and monoculture_vulnerability > 30:
            mitigation_options = [
                "Diversify intelligence architectures",
                "Introduce adversarial training variability",
                "Deploy heterogeneous model ensembles",
            ]

        # Hash for audit
        hash_input = f"{dominant_type}|{diversity_index}|{monoculture_vulnerability}"
        _ = hashlib.sha256(hash_input.encode()).hexdigest()

        return {
            "dominant_intelligence_type": dominant_type,
            "diversity_index": diversity_index,
            "monoculture_vulnerability": monoculture_vulnerability,
            "mitigation_options": mitigation_options,
        }

    def to_schema(self, result: dict[str, Any]) -> EcosystemMonocultureRisk:
        return EcosystemMonocultureRisk(
            monoculture_id=f"{PREFIX}-MON-{uuid.uuid4().hex[:8]}",
            dominant_intelligence_type=result["dominant_intelligence_type"],
            diversity_index=result["diversity_index"],
            monoculture_vulnerability=result["monoculture_vulnerability"],
            mitigation_options=result["mitigation_options"],
        )
