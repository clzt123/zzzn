"""governance/mesh/manifest — signed governance manifest management"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from governance.mesh.schemas import SignedGovernanceManifest


class GovernanceManifestSigner:
    """Creates and verifies signed governance manifests."""

    def __init__(self) -> None:
        self._manifests: dict[str, SignedGovernanceManifest] = {}

    def sign(
        self,
        region_id: str,
        policy_ids: list[str],
        signatory: str,
    ) -> SignedGovernanceManifest:
        """Sign a governance manifest for a region.

        The signature is a SHA-256 hash of the signatory + region + sorted policy IDs.
        """
        manifest_id = f"MAN-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        # Create SHA-256 signature
        payload = signatory + region_id + ",".join(sorted(policy_ids))
        signature_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()

        manifest = SignedGovernanceManifest(
            manifest_id=manifest_id,
            policy_ids=list(policy_ids),
            region_id=region_id,
            signatory=signatory,
            signature_hash=signature_hash,
        )
        self._manifests[manifest_id] = manifest
        return manifest

    def verify(self, manifest_id: str) -> bool:
        """Verify a manifest's signature by recomputing and comparing the hash."""
        manifest = self._manifests.get(manifest_id)
        if manifest is None:
            return False

        payload = manifest.signatory + manifest.region_id + ",".join(sorted(manifest.policy_ids))
        expected_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        return expected_hash == manifest.signature_hash

    def get_manifest(self, manifest_id: str) -> SignedGovernanceManifest | None:
        return self._manifests.get(manifest_id)
