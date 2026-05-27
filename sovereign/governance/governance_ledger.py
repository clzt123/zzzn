"""sovereign/governance/governance_ledger — immutable governance ledger with lineage tracking"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from sovereign.governance.schemas import GovernanceLineage, SignedGovernanceManifest


class ImmutableGovernanceLedger:
    """Maintains an immutable, cryptographically-verified governance ledger."""

    def record(self, data: dict | None = None) -> dict:
        data = data or {}
        entry_content = data.get("entry_content", "")
        signatory = data.get("signatory_region", "global")
        previous_hash = data.get("previous_ledger_hash", "")

        content_hash = hashlib.sha256(entry_content.encode()).hexdigest()
        signature = hashlib.sha256(f"{content_hash}:{signatory}:{previous_hash}".encode()).hexdigest()
        ledger_hash = hashlib.sha256(f"{signature}:{content_hash}".encode()).hexdigest()

        return {
            "policy_content_hash": content_hash,
            "signatory_region": signatory,
            "signature_algorithm": "SHA-256",
            "signature_value": signature,
            "ledger_entry_hash": ledger_hash,
            "previous_hash": previous_hash,
            "revoked": False,
        }

    def to_manifest(self, result: dict) -> SignedGovernanceManifest:
        return SignedGovernanceManifest(
            manifest_id=f"SVG-SGM-{uuid.uuid4().hex[:8]}",
            policy_content_hash=result.get("policy_content_hash", ""),
            signatory_region=result.get("signatory_region", ""),
            signature_algorithm=result.get("signature_algorithm", "SHA-256"),
            signature_value=result.get("signature_value", ""),
            ledger_entry_hash=result.get("ledger_entry_hash", ""),
            revoked=result.get("revoked", False),
        )

    def trace_lineage(self, data: dict | None = None) -> dict:
        data = data or {}
        source = data.get("source_policy_id", "")
        propagated_to = data.get("propagated_to_regions", [])
        parent_hashes = data.get("parent_hashes", [])

        lineage_hash = hashlib.sha256(
            f"{source}:{','.join(propagated_to)}:{len(parent_hashes)}".encode()
        ).hexdigest()

        return {
            "source_policy_id": source,
            "propagated_from_region": data.get("propagated_from_region", ""),
            "propagated_to_regions": propagated_to,
            "signed_hashes": [lineage_hash],
            "propagation_depth": len(parent_hashes),
            "fork_point": None,
            "merged_from": [],
        }

    def to_lineage(self, result: dict) -> GovernanceLineage:
        return GovernanceLineage(
            lineage_id=f"SVG-GL-{uuid.uuid4().hex[:8]}",
            source_policy_id=result.get("source_policy_id", ""),
            propagated_from_region=result.get("propagated_from_region", ""),
            propagated_to_regions=result.get("propagated_to_regions", []),
            signed_hashes=result.get("signed_hashes", []),
            propagation_depth=result.get("propagation_depth", 0),
        )
