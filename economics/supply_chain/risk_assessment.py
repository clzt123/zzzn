from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from economics.supply_chain.schemas import PREFIX, SupplyChainRiskAssessment


class SupplyChainRiskAssessor:
    """Assesses supply chain risks including supplier, geopolitical, and logistical threats."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        risk_category = str(src.get("risk_category", "general"))
        risk_score = float(src.get("risk_score", 0.5))
        if risk_score < 0.0:
            risk_score = 0.0
        if risk_score > 1.0:
            risk_score = 1.0

        affected_suppliers = list(src.get("affected_suppliers", []))
        mitigation_strategies = list(src.get("mitigation_strategies", []))

        content = f"{risk_category}|{risk_score}|{','.join(affected_suppliers)}|{','.join(mitigation_strategies)}"
        risk_hash = hashlib.sha256(content.encode()).hexdigest()

        return {
            "assessment_id": f"{PREFIX}-SR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "risk_category": risk_category,
            "risk_score": risk_score,
            "affected_suppliers": affected_suppliers,
            "mitigation_strategies": mitigation_strategies,
            "risk_hash": risk_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> SupplyChainRiskAssessment:
        return SupplyChainRiskAssessment(**result)
