"""Existential Survivability Matrix Builder — multi-dimensional survivability assessment."""

from __future__ import annotations

from typing import Any

from executive.meta_command.schemas import ExistentialSurvivabilityMatrix


class ExistentialSurvivabilityMatrixBuilder:
    """Builds a multi-dimensional existential survivability assessment matrix."""

    def build(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Build survivability matrix data and return computed metrics.

        Args:
            data: Dict with optional keys: matrix_id, survivability_dimensions,
                  dimensional_scores, matrix_density, overall_survivability.

        Returns:
            Dict with computed matrix metrics.
        """
        if data is None:
            data = {}

        matrix_id = data.get("matrix_id", None)
        survivability_dimensions: list[str] = list(
            data.get("survivability_dimensions", [])
        )
        dimensional_scores: list[str] = list(data.get("dimensional_scores", []))
        matrix_density = float(data.get("matrix_density", 0.0))
        overall_survivability = float(data.get("overall_survivability", 0.0))

        # Auto-compute matrix density from dimension count
        if "survivability_dimensions" in data:
            dim_count = len(survivability_dimensions)
            if dim_count > 0:
                matrix_density = round(dim_count / 10.0, 2)

        # Auto-compute overall survivability from dimension count
        if "survivability_dimensions" in data:
            dim_count = len(survivability_dimensions)
            if dim_count > 0:
                overall_survivability = min(100.0, dim_count * 12.5)

        # Parse dimensional scores for overall survivability if provided
        if "dimensional_scores" in data and dimensional_scores:
            parsed_scores: list[float] = []
            for s in dimensional_scores:
                try:
                    parsed_scores.append(float(s))
                except (ValueError, TypeError):
                    pass
            if parsed_scores:
                overall_survivability = round(
                    sum(parsed_scores) / len(parsed_scores), 2
                )

        return {
            "matrix_id": matrix_id or "EMC-MTX-0001",
            "survivability_dimensions": survivability_dimensions,
            "dimensional_scores": dimensional_scores,
            "matrix_density": matrix_density,
            "overall_survivability": overall_survivability,
        }

    def to_schema(
        self, data: dict[str, Any] | None = None
    ) -> ExistentialSurvivabilityMatrix:
        """Convert build result dict to an ExistentialSurvivabilityMatrix schema.

        Args:
            data: Raw build data.

        Returns:
            ExistentialSurvivabilityMatrix instance.
        """
        result = self.build(data)
        return ExistentialSurvivabilityMatrix(**result)
