from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from economics.supply_chain.schemas import PREFIX, GlobalInventoryLinkage


class GlobalInventoryLinkageAnalyzer:
    """Analyzes global inventory linkages across warehouses including sync quality and stockout risk."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        linked_warehouses = list(src.get("linked_warehouses", ["WH-DEFAULT"]))
        inventory_sync_score = float(src.get("inventory_sync_score", 0.8))
        if inventory_sync_score < 0.0:
            inventory_sync_score = 0.0
        if inventory_sync_score > 1.0:
            inventory_sync_score = 1.0

        stockout_risk = float(src.get("stockout_risk", 0.15))
        if stockout_risk < 0.0:
            stockout_risk = 0.0
        if stockout_risk > 1.0:
            stockout_risk = 1.0

        content = f"{','.join(linked_warehouses)}|{inventory_sync_score}|{stockout_risk}"
        linkage_hash = hashlib.sha256(content.encode()).hexdigest()

        return {
            "linkage_id": f"{PREFIX}-GI-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            "linked_warehouses": linked_warehouses,
            "inventory_sync_score": inventory_sync_score,
            "stockout_risk": stockout_risk,
            "linkage_hash": linkage_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> GlobalInventoryLinkage:
        return GlobalInventoryLinkage(**result)
