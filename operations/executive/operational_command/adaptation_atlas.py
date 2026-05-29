"""executive/operational_command/adaptation_atlas â?adaptation governance atlas component"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any, Dict

from operations.executive.operational_command.schemas import AdaptationGovernanceAtlas


class AdaptationGovernanceAtlasEngine:
    """Assesses the adaptation governance atlas."""

    def run(self, data: Any | None = None) -> dict:
        payload = data if isinstance(data, dict) else {}
        adaptation_zones = payload.get("adaptation_zones", [])
        governance_coverage = max(0.0, min(1.0, float(payload.get("governance_coverage", 1.0))))
        adaptation_readiness = max(0.0, min(1.0, float(payload.get("adaptation_readiness", 1.0))))

        raw = f"{','.join(adaptation_zones)}:{governance_coverage}:{adaptation_readiness}"
        atlas_hash = hashlib.sha256(raw.encode()).hexdigest()

        atlas_id = f"EOC-AG-{uuid.uuid4().hex[:8]}"

        return {
            "atlas_id": atlas_id,
            "adaptation_zones": list(adaptation_zones),
            "governance_coverage": governance_coverage,
            "atlas_hash": atlas_hash,
            "adaptation_readiness": adaptation_readiness,
        }

    def to_schema(self, result: dict) -> AdaptationGovernanceAtlas:
        return AdaptationGovernanceAtlas(**result)
