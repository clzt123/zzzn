from __future__ import annotations

import hashlib
import uuid

from .schemas import PolicyEvolutionGovernance


class PolicyEvolutionGovernanceEngine:
    """Chain-hashes policy versions for governance tracking."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        governance_id = data.get("governance_id", f"LPS-PE-{uuid.uuid4().hex[:12]}")
        policy_versions = data.get("policy_versions", ["v1.0", "v1.1", "v2.0"])
        evolution_fitness = data.get("evolution_fitness", 0.5)
        governance_approved = data.get("governance_approved", False)
        version_count = data.get("version_count", len(policy_versions))

        # Chain-hash policy versions
        chain = hashlib.sha256()
        for version in policy_versions:
            chain.update(version.encode())
        policy_hash_chain = data.get("policy_hash_chain", chain.hexdigest())

        return {
            "governance_id": governance_id,
            "policy_versions": policy_versions,
            "evolution_fitness": evolution_fitness,
            "policy_hash_chain": policy_hash_chain,
            "governance_approved": governance_approved,
            "version_count": version_count,
        }

    def to_schema(self, result: dict) -> PolicyEvolutionGovernance:
        return PolicyEvolutionGovernance(
            governance_id=result["governance_id"],
            policy_versions=result["policy_versions"],
            evolution_fitness=result["evolution_fitness"],
            policy_hash_chain=result["policy_hash_chain"],
            governance_approved=result["governance_approved"],
            version_count=result["version_count"],
        )
