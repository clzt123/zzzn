"""evaluation/hallucination/scorer.py â?quantitative hallucination scoring for RCA outputs

Wraps the existing HallucinationDetector and OutputGuard to produce
per-case quantitative scores across three dimensions:
1. Claim-level grounding (are claims supported by source context?)
2. Citation grounding (do citations reference real source content?)
3. Evidence support (does the reasoning text align with retrieved context?)
"""
from __future__ import annotations

from evaluation.schemas import HallucinationScore, SourceContext
from orchestrators.prompts.guardrails.hallucination_detector import HallucinationDetector
from orchestrators.prompts.guardrails.output_guard import OutputGuard


class HallucinationScorer:
    """Compute quantitative hallucination scores for RCA outputs.

    Uses the existing HallucinationDetector for claim-level analysis
    and OutputGuard for citation verification, combining them into
    a unified per-case score.
    """

    def __init__(self):
        self._claim_detector = HallucinationDetector()
        self._output_guard = OutputGuard()

    def score(
        self,
        case_id: str,
        reasoning_text: str,
        citations: list[str],
        source_context: SourceContext,
        confidence: float | None = None,
    ) -> HallucinationScore:
        """Compute hallucination score for a single RCA case.

        Args:
            case_id: Case identifier.
            reasoning_text: The raw reasoning output from the LLM.
            citations: Citations claimed in the RCA output.
            source_context: All source documents the AI had access to.
            confidence: Model-reported confidence score.

        Returns:
            HallucinationScore with dimensional breakdown.
        """
        source_texts = self._flatten_source_context(source_context)

        # Dimension 1: Claim-level grounding via HallucinationDetector
        claim_result = self._claim_detector.detect(
            generated_text=reasoning_text,
            source_documents=source_texts,
            citations=citations,
            confidence=confidence,
        )
        claim_score = 1.0 - claim_result.overall_score  # invert: 1=fully grounded

        # Dimension 2: Citation grounding via OutputGuard
        citation_result = self._output_guard.check_citations(
            citations=citations,
            source_texts=source_texts,
        )
        total_citations = len(citations)
        orphan_count = sum(
            1 for flag in citation_result.flags if flag.startswith("orphan_citations:")
        )
        if total_citations > 0:
            citation_score = (total_citations - orphan_count) / total_citations
        else:
            citation_score = 1.0 if not citations else 0.0

        # Dimension 3: Evidence support â?keyword overlap between reasoning and sources
        evidence_score = self._compute_evidence_support(reasoning_text, source_texts)

        # Aggregate score: weighted average
        overall = (0.5 * claim_score + 0.3 * citation_score + 0.2 * evidence_score)

        # Determine risk level
        if overall < 0.3:
            risk_level = "high"
        elif overall < 0.5:
            risk_level = "medium"
        elif overall < 0.8:
            risk_level = "low"
        else:
            risk_level = "none"

        return HallucinationScore(
            case_id=case_id,
            overall_score=round(1.0 - overall, 4),  # store as hallucination score (0=clean)
            claim_level_score=round(1.0 - claim_score, 4),
            citation_grounding_score=round(1.0 - citation_score, 4),
            evidence_support_score=round(1.0 - evidence_score, 4),
            hallucinated_claims=claim_result.hallucinated_claims,
            grounded_claims=claim_result.grounded_claims,
            risk_level=risk_level,
        )

    def _flatten_source_context(self, ctx: SourceContext) -> list[str]:
        """Flatten all source context structs into text strings."""
        texts: list[str] = []
        for item in ctx.graph_context:
            if isinstance(item, dict):
                texts.append(str(item))
        for item in ctx.rag_context:
            if isinstance(item, dict):
                texts.append(str(item))
        for item in ctx.sql_context:
            if isinstance(item, dict):
                texts.append(str(item))
        for item in ctx.mes_context:
            if isinstance(item, dict):
                texts.append(str(item))
        return texts

    def _compute_evidence_support(self, reasoning: str, source_texts: list[str]) -> float:
        """Compute how well the reasoning text is supported by source documents."""
        if not source_texts or not reasoning:
            return 1.0

        combined_source = " ".join(source_texts).lower()
        reasoning_lower = reasoning.lower()

        sentences = [
            s.strip()
            for s in reasoning_lower.replace("?", ".").replace("!", ".").split(".")
            if len(s.strip()) > 15
        ]

        if not sentences:
            return 1.0

        supported = 0
        for sentence in sentences:
            words = [w for w in sentence.split() if len(w) > 3]
            if not words:
                supported += 1
                continue
            found = sum(1 for w in words if w in combined_source)
            if found / len(words) >= 0.3:
                supported += 1

        return supported / len(sentences)
