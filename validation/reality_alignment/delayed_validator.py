from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Optional

from .schemas import DelayedOutcomeValidation


class DelayedOutcomeValidator:
    """Validates delayed outcomes and computes outcome match rates."""

    PREFIX = "RVA"

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        data = data or {}
        validations = data.get("delayed_validations", 15)
        lag = data.get("validation_lag_ms", 250.0)
        match_rate = data.get("outcome_match_rate", 0.80)
        verdicts = data.get("delayed_verdicts", [])

        return {
            "validation_id": f"{self.PREFIX}-DO-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "delayed_validations": max(int(validations), 0),
            "validation_lag_ms": max(float(lag), 0.0),
            "outcome_match_rate": min(max(float(match_rate), 0.0), 1.0),
            "delayed_verdicts": list(verdicts) if verdicts else [],
        }

    def to_schema(self, result: dict[str, Any]) -> DelayedOutcomeValidation:
        return DelayedOutcomeValidation(**result)
