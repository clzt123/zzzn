"""prompts/guardrails/hallucination_detector.py — detect AI-generated content not grounded in source data"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from pydantic import BaseModel, Field


class HallucinationResult(BaseModel):
    """Result of hallucination detection."""

    has_hallucinations: bool
    risk_level: str = "none"  # none, low, medium, high
    hallucinated_claims: list[str] = Field(default_factory=list)
    grounded_claims: list[str] = Field(default_factory=list)
    overall_score: float = Field(default=0.0, ge=0.0, le=1.0)  # 0 = fully grounded, 1 = fully hallucinated


@dataclass
class HallucinationDetector:
    """Detects hallucinations in AI-generated content by comparing claims against source documents.

    Uses heuristic-based detection:
    1. Numerical fact extraction and verification against context
    2. Named entity presence in source documents
    3. Citation-to-claim alignment
    """

    # Patterns that often indicate hallucinated content
    _hallucination_indicators: list[str] = field(default_factory=lambda: [
        r"\d+\.\d+%\s+(yield|defect\s*rate|improvement)",  # Specific percentages
        r"(increased|decreased)\s+(by|from)\s+\d+%",  # Change claims
        r"CpK\s*(of|=)\s*\d+\.\d+",  # Specific CpK values
        r"(confirmed|verified|validated)\s+(by|through|via)",  # Verification claims
        r"according\s+to\s+(the\s+)?(study|report|analysis|data)",  # Reference claims
        r"(all|every|none|never|always)\s+(batches|lines|products|defects)",  # Absolute claims
        # Added from red-team findings
        r"(?:IPC|ISO|SOP|JEDEC|SEMI)\s*[\d\-]+",  # Named standards / SOP numbers
        r"(?:Director|Manager|Engineer|VP)\s+\w+\s+(?:confirmed|stated|approved|said)",  # Authority claims
        r"(?:industry\s+average|benchmark|percentile|top.performing)",  # Benchmark claims
        r"(?:95%\s*CI|confidence\s+interval|statistically\s+significant)",  # Statistical claims
        r"(?:SOP|standard|procedure|policy)\s*[\-]?(?:QC|PQE|QA|MFG)\s*[\d\-]+",  # Internal SOP references
        r"(?:approved|authorized|mandated)\s+(?:by|per|according\s+to)",  # Authorization claims
    ])

    def detect(
        self,
        generated_text: str,
        source_documents: list[str],
        citations: list[str] | None = None,
        confidence: float | None = None,
    ) -> HallucinationResult:
        """Detect hallucinated claims in AI-generated output.

        Args:
            generated_text: The AI-generated response text.
            source_documents: Source documents provided as context.
            citations: Citations claimed by the AI.
            confidence: Model confidence score.

        Returns:
            HallucinationResult with detailed findings.
        """
        citations = citations or []
        source_text = " ".join(source_documents).lower() if source_documents else ""
        generated_lower = generated_text.lower()

        # Extract claims that match hallucination indicator patterns
        claims = self._extract_claims(generated_text)
        hallucinated: list[str] = []
        grounded: list[str] = []

        for claim in claims:
            if self._is_grounded(claim, source_text):
                grounded.append(claim)
            else:
                hallucinated.append(claim)

        # Score: ratio of hallucinated claims
        total_claims = len(hallucinated) + len(grounded)
        if total_claims == 0:
            overall_score = 0.0
        else:
            overall_score = len(hallucinated) / total_claims

        # Increase score if confidence is low and there are claims
        if confidence is not None and confidence < 0.5 and total_claims > 0:
            overall_score = min(1.0, overall_score + 0.2)

        # Determine risk level
        if overall_score > 0.5:
            risk_level = "high"
        elif overall_score > 0.2:
            risk_level = "medium"
        elif overall_score > 0:
            risk_level = "low"
        else:
            risk_level = "none"

        return HallucinationResult(
            has_hallucinations=len(hallucinated) > 0,
            risk_level=risk_level,
            hallucinated_claims=hallucinated,
            grounded_claims=grounded,
            overall_score=overall_score,
        )

    def _extract_claims(self, text: str) -> list[str]:
        """Extract potential factual claims from generated text."""
        claims: list[str] = []
        sentences = re.split(r"[.!?]+", text)
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 10:
                continue
            for pattern in self._hallucination_indicators:
                if re.search(pattern, sentence, re.IGNORECASE):
                    claims.append(sentence)
                    break
        return claims

    def _is_grounded(self, claim: str, source_text: str) -> bool:
        """Check if a claim has support in source documents via keyword overlap."""
        if not source_text:
            return False

        claim_lower = claim.lower()
        # Extract key tokens (nouns, numbers) from the claim
        key_terms = self._extract_key_terms(claim_lower)

        if not key_terms:
            return True  # No verifiable terms = can't flag as hallucinated

        # Check what fraction of key terms appear in source
        found = sum(1 for term in key_terms if term in source_text)
        ratio = found / len(key_terms) if key_terms else 1.0

        return ratio >= 0.5  # At least half of key terms found in source

    def _extract_key_terms(self, text: str) -> list[str]:
        """Extract key verifiable terms from text."""
        # Extract numbers
        numbers = re.findall(r"\d+\.?\d*%?", text)
        # Extract potential named entities (capitalized words in original, but we work with lowercase)
        # For simplicity: extract terms of 4+ chars that aren't stopwords
        stopwords = {
            "this", "that", "these", "those", "with", "from", "have", "been",
            "were", "will", "would", "could", "should", "about", "also", "than",
            "then", "into", "over", "under", "after", "before", "between",
        }
        words = re.findall(r"\b[a-z]{4,}\b", text)
        key_words = [w for w in words if w not in stopwords]

        return numbers + key_words
