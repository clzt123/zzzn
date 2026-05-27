from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from economics.supply_chain.schemas import PREFIX, CostDynamicOptimization


class CostDynamicOptimizer:
    """Optimizes supply chain costs dynamically with before/after evidence."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        cost_category = str(src.get("cost_category", "operational"))
        cost_before = float(src.get("cost_before", 1000.0))
        if cost_before < 0.0:
            cost_before = 0.0
        cost_after = float(src.get("cost_after", 800.0))
        if cost_after < 0.0:
            cost_after = 0.0

        if cost_before > 0:
            savings_percentage = round((cost_before - cost_after) / cost_before, 4)
        else:
            savings_percentage = 0.0

        if savings_percentage < 0.0:
            savings_percentage = 0.0
        if savings_percentage > 1.0:
            savings_percentage = 1.0

        content = f"{cost_category}|{cost_before}|{cost_after}|{savings_percentage}"
        optimization_hash = hashlib.sha256(content.encode()).hexdigest()

        return {
            "optimization_id": f"{PREFIX}-CO-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "cost_category": cost_category,
            "cost_before": cost_before,
            "cost_after": cost_after,
            "savings_percentage": savings_percentage,
            "optimization_hash": optimization_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> CostDynamicOptimization:
        return CostDynamicOptimization(**result)
