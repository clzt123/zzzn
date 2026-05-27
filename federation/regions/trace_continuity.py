"""federation/regions/trace_continuity — cryptographic trace continuity verification"""

from __future__ import annotations

import hashlib
import json
import uuid

from federation.regions.schemas import TraceContinuityProof


class TraceContinuityVerifier:
    """Records and verifies cross-region trace continuity proofs."""

    def __init__(self) -> None:
        self._proofs: dict[str, TraceContinuityProof] = {}

    def _compute_hash(self, trace_id: str, events: list[dict]) -> str:
        payload = json.dumps({"trace_id": trace_id, "events": events}, sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def record(
        self,
        trace_id: str,
        source_region: str,
        target_region: str,
        events: list[dict],
    ) -> TraceContinuityProof:
        verification_hash = self._compute_hash(trace_id, events)
        proof = TraceContinuityProof(
            proof_id=f"TCP-{uuid.uuid4().hex[:8]}",
            trace_id=trace_id,
            source_region=source_region,
            target_region=target_region,
            events=events,
            continuity_verified=True,
            verification_hash=verification_hash,
        )
        self._proofs[proof.proof_id] = proof
        return proof

    def verify(self, proof_id: str) -> bool:
        proof = self._proofs.get(proof_id)
        if proof is None:
            return False
        expected_hash = self._compute_hash(proof.trace_id, proof.events)
        return expected_hash == proof.verification_hash

    def list_proofs(self, region: str | None = None) -> list[TraceContinuityProof]:
        if region is None:
            return list(self._proofs.values())
        return [
            p for p in self._proofs.values()
            if p.source_region == region or p.target_region == region
        ]
