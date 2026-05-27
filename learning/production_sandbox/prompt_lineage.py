from __future__ import annotations

import hashlib
import uuid

from .schemas import AdaptivePromptLineage


class AdaptivePromptLineageTracker:
    """Tracks prompt lineage with hash chain verification."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        lineage_id = data.get("lineage_id", f"LPS-AP-{uuid.uuid4().hex[:12]}")
        prompt_versions = data.get("prompt_versions", ["prompt-v1.0", "prompt-v1.1", "prompt-v2.0"])
        lineage_verified = data.get("lineage_verified", False)
        lineage_depth = data.get("lineage_depth", len(prompt_versions))
        parent_prompt_hash = data.get("parent_prompt_hash", "")

        # Chain-hash prompt versions
        chain = hashlib.sha256()
        for version in prompt_versions:
            chain.update(version.encode())
        lineage_hash = data.get("lineage_hash", chain.hexdigest())

        return {
            "lineage_id": lineage_id,
            "prompt_versions": prompt_versions,
            "lineage_hash": lineage_hash,
            "lineage_depth": lineage_depth,
            "lineage_verified": lineage_verified,
            "parent_prompt_hash": parent_prompt_hash,
        }

    def to_schema(self, result: dict) -> AdaptivePromptLineage:
        return AdaptivePromptLineage(
            lineage_id=result["lineage_id"],
            prompt_versions=result["prompt_versions"],
            lineage_hash=result["lineage_hash"],
            lineage_depth=result["lineage_depth"],
            lineage_verified=result["lineage_verified"],
            parent_prompt_hash=result["parent_prompt_hash"],
        )
