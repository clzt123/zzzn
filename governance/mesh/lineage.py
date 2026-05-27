"""governance/mesh/lineage — policy lineage tracking"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from governance.mesh.schemas import PolicyLineageEntry


class PolicyLineageTracker:
    """Tracks the lineage chain of policies across their lifecycle."""

    def __init__(self) -> None:
        self._entries: dict[str, list[PolicyLineageEntry]] = {}

    def record(
        self,
        policy_id: str,
        action: str,
        region: str,
        content_hash: str,
        previous_hash: str = "",
    ) -> PolicyLineageEntry:
        """Record a new lineage entry for a policy.

        If no previous_hash is provided, it is computed from the last entry in the chain.
        """
        entry_id = f"LE-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        # If no previous_hash given, derive it from the chain
        if not previous_hash:
            chain = self._entries.get(policy_id, [])
            if chain:
                previous_hash = chain[-1].content_hash

        entry = PolicyLineageEntry(
            entry_id=entry_id,
            policy_id=policy_id,
            action=action,
            region=region,
            content_hash=content_hash,
            previous_hash=previous_hash,
        )

        if policy_id not in self._entries:
            self._entries[policy_id] = []
        self._entries[policy_id].append(entry)
        return entry

    def get_chain(self, policy_id: str) -> list[PolicyLineageEntry]:
        """Get the full lineage chain for a policy, ordered by timestamp."""
        entries = self._entries.get(policy_id, [])
        return sorted(entries, key=lambda e: e.timestamp)

    def verify_chain(self, policy_id: str) -> bool:
        """Verify the hash chain integrity for a policy.

        Each entry's previous_hash must match the previous entry's content_hash.
        """
        chain = self.get_chain(policy_id)
        if len(chain) <= 1:
            return True  # Single entry or empty chain is trivially valid

        for i in range(1, len(chain)):
            if chain[i].previous_hash != chain[i - 1].content_hash:
                return False
        return True

    def chain_length(self, policy_id: str) -> int:
        """Return the number of entries in the chain for a policy."""
        return len(self._entries.get(policy_id, []))
