from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from .schemas import TruthConvergence


class TruthConvergenceMonitor:
    """Monitors truth convergence for the truth loop."""

    def __init__(self) -> None:
        self._convergence_rate: float = 0.0
        self._divergence_episodes: int = 0
        self._convergence_timeline: list[str] = []
        self._convergence_hash: str = ""
        self._stable_convergence: bool = False

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        self._convergence_rate = data.get("convergence_rate", 0.0)
        self._divergence_episodes = data.get("divergence_episodes", 0)
        self._convergence_timeline = list(data.get("convergence_timeline", []))
        self._stable_convergence = data.get("stable_convergence", False)

        raw = f"{self._convergence_rate}:{self._divergence_episodes}:{';'.join(self._convergence_timeline)}:{self._stable_convergence}"
        self._convergence_hash = hashlib.sha256(raw.encode()).hexdigest()

        return {
            "convergence_rate": self._convergence_rate,
            "divergence_episodes": self._divergence_episodes,
            "convergence_timeline": list(self._convergence_timeline),
            "convergence_hash": self._convergence_hash,
            "stable_convergence": self._stable_convergence,
        }

    def to_schema(self, result: dict[str, Any]) -> TruthConvergence:
        return TruthConvergence(
            convergence_rate=result.get("convergence_rate", 0.0),
            divergence_episodes=result.get("divergence_episodes", 0),
            convergence_timeline=list(result.get("convergence_timeline", [])),
            convergence_hash=result.get("convergence_hash", ""),
            stable_convergence=result.get("stable_convergence", False),
        )
