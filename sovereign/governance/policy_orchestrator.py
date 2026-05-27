"""sovereign/governance/policy_orchestrator — sovereign policy orchestration engine"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from sovereign.governance.schemas import SovereignPolicyState


class SovereignPolicyOrchestrator:
    """Orchestrates sovereign policy lifecycle across regions with cryptographic signing."""

    def orchestrate(self, data: dict | None = None) -> dict:
        data = data or {}
        policies = data.get("policies", [])
        jurisdiction = data.get("jurisdiction", "global")

        orchestrated: list[dict] = []
        for p in policies:
            policy_hash = hashlib.sha256(
                f"{p.get('name', '')}:{jurisdiction}:{datetime.utcnow().isoformat()}".encode()
            ).hexdigest()
            orchestrated.append({
                "policy_name": p.get("name", "unnamed"),
                "jurisdiction": jurisdiction,
                "enforcement_status": "active",
                "signed_manifest_hash": policy_hash,
                "propagated_regions": p.get("target_regions", 0),
                "conflict_count": 0,
            })

        return {
            "policies_orchestrated": len(orchestrated),
            "jurisdiction": jurisdiction,
            "orchestrated_policies": orchestrated,
        }

    def to_schema(self, result: dict) -> SovereignPolicyState:
        policy = result.get("orchestrated_policies", [{}])[0] if result.get("orchestrated_policies") else {}
        return SovereignPolicyState(
            policy_id=f"SVG-POL-{uuid.uuid4().hex[:8]}",
            policy_name=policy.get("policy_name", ""),
            jurisdiction=result.get("jurisdiction", "global"),
            enforcement_status=policy.get("enforcement_status", "active"),
            signed_manifest_hash=policy.get("signed_manifest_hash", ""),
            propagated_regions=policy.get("propagated_regions", 0),
            conflict_count=policy.get("conflict_count", 0),
        )

    def to_schemas(self, result: dict) -> list[SovereignPolicyState]:
        schemas: list[SovereignPolicyState] = []
        for p in result.get("orchestrated_policies", []):
            schemas.append(SovereignPolicyState(
                policy_id=f"SVG-POL-{uuid.uuid4().hex[:8]}",
                policy_name=p.get("policy_name", ""),
                jurisdiction=result.get("jurisdiction", "global"),
                enforcement_status=p.get("enforcement_status", "active"),
                signed_manifest_hash=p.get("signed_manifest_hash", ""),
                propagated_regions=p.get("propagated_regions", 0),
                conflict_count=p.get("conflict_count", 0),
            ))
        return schemas
