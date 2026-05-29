"""ConstitutionEvolutionEngine — evolves a constitution through amendments."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from governance.constitutional.ai.schemas import SelfEvolvingConstitution


class ConstitutionEvolutionEngine:
    """Processes constitutional amendments and increments the evolution epoch."""

    def evolve(self, data: dict[str, Any]) -> dict[str, Any]:
        """Evolve a constitution by applying amendments.

        Parameters
        ----------
        data : dict
            Expected keys:
            - constitution_id (str)
            - version (str, default "1.0.0")
            - articles (list[str])
            - amendments (list[dict]) — each dict should have at least an "article" key
            - alignment_score (float, default 0.0)
            - ratified_by (list[str])

        Returns
        -------
        dict[str, Any]
        """
        articles: list[str] = list(data.get("articles", []))
        amendments: list[dict] = list(data.get("amendments", []))

        # Apply each amendment
        for amendment in amendments:
            idx = amendment.get("index")
            if isinstance(idx, int) and 0 <= idx < len(articles):
                articles[idx] = amendment.get("text", articles[idx])
            elif amendment.get("text"):
                articles.append(amendment["text"])

        result = {
            "constitution_id": data.get("constitution_id", ""),
            "version": data.get("version", "1.0.0"),
            "articles": articles,
            "amendments": amendments,
            "evolution_epoch": data.get("evolution_epoch", 0) + 1,
            "alignment_score": float(data.get("alignment_score", 0.0)),
            "is_active": data.get("is_active", True),
            "ratified_by": list(data.get("ratified_by", [])),
            "content_hash": str(hash("".join(articles))),
        }
        return result

    def to_schema(self, result: dict[str, Any]) -> SelfEvolvingConstitution:
        """Convert a result dict into a SelfEvolvingConstitution model."""
        return SelfEvolvingConstitution(**result)
