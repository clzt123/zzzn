"""simulation/civilization/resilience_scorer — civilization resilience scoring engine"""

from __future__ import annotations

import hashlib
import json
import uuid

from simulation.civilization.schemas import CivilizationResilienceScore


class CivilizationResilienceScorer:
    """Performs multi-dimensional civilization resilience scoring."""

    def score(self, data: dict | None = None) -> dict:
        data = data or {}

        resilience_dimensions = data.get("dimensions", {})
        if not resilience_dimensions:
            resilience_dimensions = {
                "economic": 0.78,
                "social": 0.82,
                "political": 0.71,
                "environmental": 0.65,
                "technological": 0.88,
            }

        overall = float(data.get("overall", 0.0))
        if overall == 0.0:
            dims = list(resilience_dimensions.values())
            overall = sum(dims) / len(dims) if dims else 0.0

        stress_tol = float(data.get("stress_tolerance", 0.75))
        adapt_speed = float(data.get("adaptation_speed", 0.68))

        hash_input = json.dumps(
            {"dimensions": resilience_dimensions, "overall": overall, "stress_tol": stress_tol, "adapt": adapt_speed},
            sort_keys=True,
            default=str,
        )
        model_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "resilience_dimensions": resilience_dimensions,
            "overall_resilience": overall,
            "stress_tolerance": stress_tol,
            "adaptation_speed": adapt_speed,
            "scoring_model_hash": model_hash,
        }

    def to_schema(self, result: dict) -> CivilizationResilienceScore:
        return CivilizationResilienceScore(
            score_id=f"SIMC-RS-{uuid.uuid4().hex[:8]}",
            resilience_dimensions=result["resilience_dimensions"],
            overall_resilience=result["overall_resilience"],
            stress_tolerance=result["stress_tolerance"],
            adaptation_speed=result["adaptation_speed"],
            scoring_model_hash=result["scoring_model_hash"],
        )
