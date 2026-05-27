"""AutonomousLawPropagator — propagates laws across regions with SHA-256 signing."""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from civilization.governance.schemas import PREFIX, AutonomousLaw


class AutonomousLawPropagator:
    """Propagator for autonomous laws across jurisdictions with cryptographic signing."""

    def propagate(self, data: dict) -> dict:
        """Propagate a law across regions, producing a cryptographically signed entry.

        Args:
            data: dict with optional keys: law_name, jurisdiction, auto_propagated, enforcement_status

        Returns:
            dict with propagated law state
        """
        law_name = data.get("law_name", "Autonomous Governance Act")
        jurisdiction = data.get("jurisdiction", "All Regions")
        auto_propagated = data.get("auto_propagated", True)
        enforcement_status = data.get("enforcement_status", "active")

        payload = f"{law_name}|{jurisdiction}|{datetime.utcnow().isoformat()}"
        propagation_signature = hashlib.sha256(payload.encode("utf-8")).hexdigest()

        return {
            "law_id": f"{PREFIX}-LAW-{uuid.uuid4().hex[:8]}",
            "law_name": law_name,
            "jurisdiction": jurisdiction,
            "auto_propagated": auto_propagated,
            "propagation_signature": propagation_signature,
            "enforcement_status": enforcement_status,
        }

    def to_schema(self, result: dict) -> AutonomousLaw:
        """Convert propagated result dictionary to an AutonomousLaw schema object."""
        return AutonomousLaw(
            law_id=result.get("law_id", f"{PREFIX}-LAW-{uuid.uuid4().hex[:8]}"),
            law_name=result.get("law_name", ""),
            jurisdiction=result.get("jurisdiction", ""),
            auto_propagated=result.get("auto_propagated", False),
            propagation_signature=result.get("propagation_signature", ""),
            enforcement_status=result.get("enforcement_status", "pending"),
        )
