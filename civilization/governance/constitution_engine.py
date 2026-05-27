"""CivilizationConstitutionEngine — processes constitution articles and amendments."""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from civilization.governance.schemas import PREFIX, CivilizationConstitution


class CivilizationConstitutionEngine:
    """Engine for governing constitutional articles, amendments, and stability analysis."""

    def govern(self, data: dict) -> dict:
        """Process constitutional data and produce a stability assessment.

        Args:
            data: dict with optional keys: articles, amendments, ratified_regions, is_active

        Returns:
            dict with processed constitution state
        """
        articles = data.get("articles", ["Article I: Sovereignty rests with the autonomous civilization."])
        amendments = data.get("amendments", [])
        ratified_regions = data.get("ratified_regions", len(articles))
        is_active = data.get("is_active", True)

        all_articles = list(articles) + list(amendments)
        amendment_count = len(amendments)
        stability_score = min(100.0, (len(all_articles) * 10.0) / max(1, amendment_count + 1) + ratified_regions * 2.0)

        if not is_active:
            stability_score *= 0.5

        lineage_content = "|".join(all_articles) + str(datetime.utcnow().isoformat())
        lineage_hash = hashlib.sha256(lineage_content.encode("utf-8")).hexdigest()

        return {
            "constitution_id": f"{PREFIX}-CONST-{uuid.uuid4().hex[:8]}",
            "articles": all_articles,
            "ratified_regions": ratified_regions,
            "amendment_count": amendment_count,
            "stability_score": round(stability_score, 2),
            "is_active": is_active,
            "lineage_hash": lineage_hash,
        }

    def to_schema(self, result: dict) -> CivilizationConstitution:
        """Convert processed result dictionary to a CivilizationConstitution schema object."""
        return CivilizationConstitution(
            constitution_id=result.get("constitution_id", f"{PREFIX}-CONST-{uuid.uuid4().hex[:8]}"),
            articles=result.get("articles", []),
            ratified_regions=result.get("ratified_regions", 0),
            amendment_count=result.get("amendment_count", 0),
            stability_score=result.get("stability_score", 0.0),
            is_active=result.get("is_active", True),
            lineage_hash=result.get("lineage_hash", ""),
        )
