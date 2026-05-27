"""cognitive — cognitive decision and intelligence layer for autonomous enterprise mesh

Governance Rules (mandatory):
1. All cognitive reasoning MUST be explainable — every decision carries a DecisionExplanation.
2. All policy recommendations MUST pass through approval gating — StrategyRecommendation.approval_required.
3. All policy propagation MUST be signed — PolicyReasoning includes SHA-256 signature.
4. All predictive models MUST be validated via replay — CognitiveSimulationEngine replays against historical data.
5. All enterprise intelligence MUST correlate lineage — DecisionLineage tracks every reasoning path.
6. All semantic ontologies MUST be semantically versioned — schemas carry __version__ and are Pydantic v2.
7. All simulation artifacts MUST be immutable — content-addressed via SHA-256 hashing.
"""

from __future__ import annotations

__version__ = "1.0.0"
