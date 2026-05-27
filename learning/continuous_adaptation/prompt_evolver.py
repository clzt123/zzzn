from __future__ import annotations

import hashlib
import uuid

from .schemas import AdaptivePromptEvolution


class AdaptivePromptEvolver:
    """Simulates prompt evolution with chain hashing."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        evolution_id = data.get("evolution_id", str(uuid.uuid4()))
        prompt_versions = data.get("prompt_versions", ["v1.0", "v1.1", "v2.0"])
        evolution_fitness = data.get("evolution_fitness", 0.7)
        stability_preserved = data.get("stability_preserved", True)

        # Chain hash prompt versions
        chain_hasher = hashlib.sha256()
        for version in prompt_versions:
            chain_hasher.update(version.encode())
        prompt_hash_chain = data.get("prompt_hash_chain", chain_hasher.hexdigest())

        return {
            "evolution_id": evolution_id,
            "prompt_versions": prompt_versions,
            "evolution_fitness": evolution_fitness,
            "prompt_hash_chain": prompt_hash_chain,
            "stability_preserved": stability_preserved,
        }

    def to_schema(self, result: dict) -> AdaptivePromptEvolution:
        return AdaptivePromptEvolution(
            evolution_id=result["evolution_id"],
            prompt_versions=result["prompt_versions"],
            evolution_fitness=result["evolution_fitness"],
            prompt_hash_chain=result["prompt_hash_chain"],
            stability_preserved=result["stability_preserved"],
        )
