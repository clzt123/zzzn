"""ConstitutionalInheritanceNetworkBuilder — tracks constitutional lineage and inheritance across agent networks."""
from __future__ import annotations

import hashlib
from typing import Any

from governance.constitutional.multi_agent.schemas import ConstitutionalInheritanceNetwork


class ConstitutionalInheritanceNetworkBuilder:
    """Builds and analyzes constitutional inheritance graphs for multi-agent systems."""

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run inheritance network analysis on the provided data.

        Parameters
        ----------
        data : dict | None
            Expected keys: network_id, root_constitution_id, inherited_constitutions,
            inheritance_depth, amendment_propagation_status, fork_count, merge_count,
            network_coherence, network_hash

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            return {
                "network_id": "",
                "root_constitution_id": "",
                "inherited_constitutions": [],
                "inheritance_depth": 0,
                "amendment_propagation_status": "",
                "fork_count": 0,
                "merge_count": 0,
                "network_coherence": 0.0,
                "network_hash": "",
            }

        root_constitution_id: str = str(data.get("root_constitution_id", ""))
        inherited_constitutions: list[str] = list(data.get("inherited_constitutions", []))
        inheritance_depth: int = int(data.get("inheritance_depth", 0))
        amendment_propagation_status: str = str(data.get("amendment_propagation_status", ""))
        fork_count: int = int(data.get("fork_count", 0))
        merge_count: int = int(data.get("merge_count", 0))
        network_coherence: float = round(max(0.0, min(1.0, float(data.get("network_coherence", 0.0)))), 4)

        # Auto-detect propagation status from depth and coherence
        if not amendment_propagation_status and inheritance_depth > 0:
            if network_coherence >= 0.7:
                amendment_propagation_status = "propagated"
            elif network_coherence >= 0.3:
                amendment_propagation_status = "propagating"
            else:
                amendment_propagation_status = "blocked"

        # Generate deterministic hash from data content
        content = (
            root_constitution_id
            + ",".join(inherited_constitutions)
            + str(inheritance_depth)
            + amendment_propagation_status
            + str(fork_count)
            + str(merge_count)
            + str(network_coherence)
        )
        network_hash: str = hashlib.sha256(content.encode("utf-8")).hexdigest()

        return {
            "network_id": data.get("network_id", ""),
            "root_constitution_id": root_constitution_id,
            "inherited_constitutions": inherited_constitutions,
            "inheritance_depth": inheritance_depth,
            "amendment_propagation_status": amendment_propagation_status,
            "fork_count": fork_count,
            "merge_count": merge_count,
            "network_coherence": network_coherence,
            "network_hash": network_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalInheritanceNetwork:
        """Convert a result dict into a ConstitutionalInheritanceNetwork model."""
        return ConstitutionalInheritanceNetwork(**result)
