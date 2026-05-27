from __future__ import annotations

from typing import Any

from .schemas import DriftConvergence


class DriftConverger:
    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        drift_magnitude: float = data.get("drift_magnitude", 0.0)
        convergence_rate: float = data.get("convergence_rate", 0.0)
        convergence_steps: int = data.get("convergence_steps", 0)

        drift_detected: bool = drift_magnitude > 0.1

        return {
            "drift_detected": drift_detected,
            "drift_magnitude": drift_magnitude,
            "convergence_rate": convergence_rate,
            "convergence_steps": convergence_steps,
        }

    def to_schema(self, result: dict[str, Any]) -> DriftConvergence:
        return DriftConvergence(
            drift_detected=result.get("drift_detected", False),
            drift_magnitude=result.get("drift_magnitude", 0.0),
            convergence_rate=result.get("convergence_rate", 0.0),
            convergence_steps=result.get("convergence_steps", 0),
        )
