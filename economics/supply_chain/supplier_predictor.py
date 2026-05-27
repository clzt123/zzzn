from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from economics.supply_chain.schemas import PREFIX, SupplierBehaviorPrediction


class SupplierBehaviorPredictor:
    """Predicts supplier behavior including reliability and delivery performance."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        supplier_id = str(src.get("supplier_id", "SUP-001"))
        predicted_reliability = float(src.get("predicted_reliability", 0.85))
        if predicted_reliability < 0.0:
            predicted_reliability = 0.0
        if predicted_reliability > 1.0:
            predicted_reliability = 1.0

        predicted_delivery_time = float(src.get("predicted_delivery_time", 7.0))
        if predicted_delivery_time < 0.0:
            predicted_delivery_time = 0.0

        behavior_confidence = float(src.get("behavior_confidence", 0.75))
        if behavior_confidence < 0.0:
            behavior_confidence = 0.0
        if behavior_confidence > 1.0:
            behavior_confidence = 1.0

        content = f"{supplier_id}|{predicted_reliability}|{predicted_delivery_time}|{behavior_confidence}"
        prediction_hash = hashlib.sha256(content.encode()).hexdigest()

        return {
            "prediction_id": f"{PREFIX}-SB-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "supplier_id": supplier_id,
            "predicted_reliability": predicted_reliability,
            "predicted_delivery_time": predicted_delivery_time,
            "behavior_confidence": behavior_confidence,
            "prediction_hash": prediction_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> SupplierBehaviorPrediction:
        return SupplierBehaviorPrediction(**result)
