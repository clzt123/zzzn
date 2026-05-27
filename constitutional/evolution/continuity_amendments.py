"""ContinuityPreservingAmendmentEngine — SHA-256 signed amendments."""
from __future__ import annotations

import hashlib
from typing import Any

from constitutional.evolution.schemas import ContinuityPreservingAmendment


class ContinuityPreservingAmendmentEngine:
    """Creates and verifies SHA-256 signed amendments that preserve constitutional continuity.

    Each amendment is cryptographically signed so that its integrity and
    continuity across generations can be independently verified.
    """

    def create(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a continuity-preserving amendment.

        Parameters
        ----------
        data : dict
            Expected keys:
            - text (str) — amendment text
            - generation (int, default 0) — generation this amendment belongs to
            - prior_hash (str, optional) — hash of prior amendment for chaining

        Returns
        -------
        dict[str, Any]
        """
        text: str = str(data.get("text", ""))
        generation: int = int(data.get("generation", 0))
        prior_hash: str = str(data.get("prior_hash", ""))

        # Build the payload to sign
        payload = f"generation={generation}|text={text}|prior={prior_hash}"

        # SHA-256 signature
        signature: str = hashlib.sha256(payload.encode("utf-8")).hexdigest()

        # Continuity is preserved if we have a prior hash to chain against
        continuity_preserved: bool = bool(prior_hash) or generation == 0

        result = {
            "amendment_id": data.get("amendment_id", ""),
            "amendment_text": text[:200],
            "continuity_preserved": continuity_preserved,
            "amendment_signature": signature,
            "generation_inherited": generation,
            "_full_text": text,
            "_payload": payload,
            "_prior_hash": prior_hash,
        }
        return result

    def verify(self, result: dict[str, Any]) -> bool:
        """Verify that an amendment's signature matches its content.

        Parameters
        ----------
        result : dict
            A result dict from create() containing _payload and amendment_signature.

        Returns
        -------
        bool
        """
        payload: str = str(result.get("_payload", ""))
        expected: str = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        actual: str = str(result.get("amendment_signature", ""))
        return expected == actual

    def batch_create(
        self, amendments_data: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Create multiple chained amendments.

        Parameters
        ----------
        amendments_data : list[dict]
            Each dict with 'text' and optionally 'generation'.

        Returns
        -------
        list[dict]
        """
        results: list[dict[str, Any]] = []
        prior_hash: str = ""
        for entry in amendments_data:
            entry_with_prior = dict(entry)
            entry_with_prior.setdefault("prior_hash", prior_hash)
            result = self.create(entry_with_prior)
            prior_hash = result["amendment_signature"]
            results.append(result)
        return results

    def to_schema(self, result: dict[str, Any]) -> ContinuityPreservingAmendment:
        """Convert a result dict into a ContinuityPreservingAmendment model."""
        schema_data = {k: v for k, v in result.items() if not k.startswith("_")}
        return ContinuityPreservingAmendment(**schema_data)
