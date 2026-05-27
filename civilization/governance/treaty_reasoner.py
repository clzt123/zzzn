"""TreatyReasoningEngine — reasons about inter-region treaties."""
from __future__ import annotations

import uuid

from civilization.governance.schemas import PREFIX, TreatyReasoning


class TreatyReasoningEngine:
    """Engine for reasoning about inter-region treaties and estimating agreement probability."""

    def reason(self, data: dict) -> dict:
        """Reason about a treaty negotiation between regions.

        Args:
            data: dict with optional keys: regions, terms, reasoning_steps

        Returns:
            dict with treaty reasoning results
        """
        regions = data.get("regions", ["Region-Alpha", "Region-Beta"])
        terms = data.get("terms", ["Mutual Defense", "Trade Agreement", "Data Sovereignty"])
        reasoning_steps = data.get(
            "reasoning_steps",
            ["Assess mutual interests", "Evaluate conflict risks", "Project collaborative outcomes"],
        )

        agreement_prob = min(100.0, len(terms) * 25.0 + len(reasoning_steps) * 5.0)
        agreement_prob = max(0.0, agreement_prob)

        return {
            "treaty_id": f"{PREFIX}-TREATY-{uuid.uuid4().hex[:8]}",
            "participating_regions": regions,
            "treaty_terms": terms,
            "reasoning_chain": reasoning_steps,
            "agreement_probability": round(agreement_prob, 2),
        }

    def to_schema(self, result: dict) -> TreatyReasoning:
        """Convert reasoning result dictionary to a TreatyReasoning schema object."""
        return TreatyReasoning(
            treaty_id=result.get("treaty_id", f"{PREFIX}-TREATY-{uuid.uuid4().hex[:8]}"),
            participating_regions=result.get("participating_regions", []),
            treaty_terms=result.get("treaty_terms", []),
            reasoning_chain=result.get("reasoning_chain", []),
            agreement_probability=result.get("agreement_probability", 0.0),
        )
