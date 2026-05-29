"""optimization/prompt_optimizer â?recommendation-only, no mutation"""

from __future__ import annotations

import uuid

from operations.optimization.schemas import PromptOptimization


class PromptOptimizationRecommender:
    """Analyzes prompts and recommends optimization (never mutates)."""

    def analyze(
        self,
        prompt_id: str,
        prompt_text: str,
        avg_tokens: int = 0,
    ) -> PromptOptimization:
        rid = f"prompt-opt-{uuid.uuid4().hex[:8]}"
        word_count = len(prompt_text.split())
        optimized_tokens = int(avg_tokens * 0.8) if avg_tokens > 0 else max(10, word_count)

        improvement = 0.0
        if avg_tokens > 0 and optimized_tokens < avg_tokens:
            improvement = (avg_tokens - optimized_tokens) / avg_tokens * 100

        return PromptOptimization(
            recommendation_id=rid,
            target=prompt_id,
            prompt_id=prompt_id,
            current_tokens=avg_tokens,
            optimized_tokens=optimized_tokens,
            current_state=f"{avg_tokens} tokens",
            recommended_state=f"{optimized_tokens} tokens",
            expected_improvement_pct=round(improvement, 2),
            confidence=0.7,
        )
