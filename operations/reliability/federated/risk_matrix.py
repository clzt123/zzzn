"""risk_matrix â?region risk matrix assessment"""

from __future__ import annotations

from operations.reliability.federated.schemas import RegionRiskMatrix


class RegionRiskMatrixBuilder:
    """Builds risk matrices for individual regions and compares them."""

    def build(self, region_id: str, risk_dimensions: dict[str, float]) -> RegionRiskMatrix:
        if not risk_dimensions:
            return RegionRiskMatrix(
                region_id=region_id,
                risk_dimensions={},
                overall_risk_score=0.0,
                risk_level="low",
            )

        mean_score = sum(risk_dimensions.values()) / len(risk_dimensions)
        mean_score = max(0.0, min(1.0, mean_score))

        if mean_score >= 0.8:
            risk_level = "critical"
        elif mean_score >= 0.6:
            risk_level = "high"
        elif mean_score >= 0.3:
            risk_level = "medium"
        else:
            risk_level = "low"

        return RegionRiskMatrix(
            region_id=region_id,
            risk_dimensions=risk_dimensions,
            overall_risk_score=round(mean_score, 4),
            risk_level=risk_level,
        )

    @staticmethod
    def compare(matrices: list[RegionRiskMatrix]) -> dict:
        if not matrices:
            return {
                "highest_risk_region": None,
                "highest_risk_score": 0.0,
                "region_count": 0,
            }

        highest = max(matrices, key=lambda m: m.overall_risk_score)

        return {
            "highest_risk_region": highest.region_id,
            "highest_risk_score": highest.overall_risk_score,
            "region_count": len(matrices),
        }
