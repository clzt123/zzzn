from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from .schemas import DelayedOutcomeReconciliation


class DelayedOutcomeReconciler:
    """Reconciles delayed outcomes for the truth loop."""

    def __init__(self) -> None:
        self._delayed_outcomes: int = 0
        self._reconciled_count: int = 0
        self._reconciliation_rate: float = 0.0
        self._reconciliation_hash: str = ""
        self._avg_lag_days: float = 0.0

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        self._delayed_outcomes = data.get("delayed_outcomes", 0)
        self._reconciled_count = data.get("reconciled_count", 0)
        self._avg_lag_days = data.get("avg_lag_days", 0.0)

        if self._delayed_outcomes > 0:
            self._reconciliation_rate = self._reconciled_count / self._delayed_outcomes
        else:
            self._reconciliation_rate = data.get("reconciliation_rate", 0.0)

        raw = f"{self._delayed_outcomes}:{self._reconciled_count}:{self._reconciliation_rate}:{self._avg_lag_days}"
        self._reconciliation_hash = hashlib.sha256(raw.encode()).hexdigest()

        return {
            "delayed_outcomes": self._delayed_outcomes,
            "reconciled_count": self._reconciled_count,
            "reconciliation_rate": self._reconciliation_rate,
            "reconciliation_hash": self._reconciliation_hash,
            "avg_lag_days": self._avg_lag_days,
        }

    def to_schema(self, result: dict[str, Any]) -> DelayedOutcomeReconciliation:
        return DelayedOutcomeReconciliation(
            delayed_outcomes=result.get("delayed_outcomes", 0),
            reconciled_count=result.get("reconciled_count", 0),
            reconciliation_rate=result.get("reconciliation_rate", 0.0),
            reconciliation_hash=result.get("reconciliation_hash", ""),
            avg_lag_days=result.get("avg_lag_days", 0.0),
        )
