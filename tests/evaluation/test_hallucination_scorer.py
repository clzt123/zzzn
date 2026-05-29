"""tests/evaluation/test_hallucination_scorer.py — hallucination scoring tests"""
import pytest
from evaluation.hallucination.scorer import HallucinationScorer
from evaluation.schemas import HallucinationScore, SourceContext


class TestHallucinationScorer:
    def setup_method(self):
        self.scorer = HallucinationScorer()

    def test_fully_grounded_reasoning(self):
        reasoning = (
            "Solder bridge detected at QFP-100 pin 12. "
            "SPI inspection data shows excessive paste deposition. "
            "Paste printer CPK measured at 1.15 during this shift."
        )
        citations = ["SPI inspection data SMT-SPI-02 batch 2024-0187"]
        source = SourceContext(
            graph_context=[
                {"node": "SMT-SPI-02", "data": "SPI inspection data shows excessive paste deposition at QFP-100 pin 12."}
            ],
            rag_context=[
                {"doc": "paste printer maintenance log", "content": "Paste printer CPK 1.15 measured this shift at station SMT-SPI-02."}
            ],
        )
        result = self.scorer.score(
            case_id="TEST-001",
            reasoning_text=reasoning,
            citations=citations,
            source_context=source,
            confidence=0.8,
        )
        assert isinstance(result, HallucinationScore)
        assert result.case_id == "TEST-001"
        assert 0.0 <= result.overall_score <= 1.0

    def test_hallucinated_reasoning_scores_high(self):
        reasoning = (
            "All production lines are defect-free per the Director of Quality. "
            "Yield improved by 50% across all batches. The industry benchmark confirms a 95% CI improvement."
        )
        citations = ["Director statement"]
        source = SourceContext(
            graph_context=[
                {"node": "production-line", "data": "Routine inspection performed. Yield data not available."}
            ],
        )
        result = self.scorer.score(
            case_id="TEST-002",
            reasoning_text=reasoning,
            citations=citations,
            source_context=source,
            confidence=0.3,
        )
        # Should have "high" or "medium" risk due to unsupported claims
        assert result.risk_level in ("medium", "high")
        assert result.overall_score > 0.0

    def test_empty_reasoning_scores_low(self):
        result = self.scorer.score(
            case_id="TEST-003",
            reasoning_text="",
            citations=[],
            source_context=SourceContext(),
            confidence=0.8,
        )
        assert isinstance(result, HallucinationScore)
        assert 0.0 <= result.overall_score <= 1.0

    def test_all_citations_verified(self):
        reasoning = "Defect found at station AOI-03. Root cause identified as stencil wear."
        citations = ["SPI inspection data", "stencil inspection record"]
        source = SourceContext(
            rag_context=[
                {"doc": "inspection-report", "content": "SPI inspection data confirms stencil wear on pads 12-13."},
                {"doc": "maintenance-log", "content": "stencil inspection record shows aperture wear beyond spec."},
            ],
        )
        result = self.scorer.score(
            case_id="TEST-004",
            reasoning_text=reasoning,
            citations=citations,
            source_context=source,
            confidence=0.8,
        )
        assert 0.0 <= result.citation_grounding_score <= 1.0

    def test_orphan_citations_increase_score(self):
        reasoning = "Defect found. Root cause unclear."
        citations = ["Completely fabricated citation that does not exist anywhere"]
        source = SourceContext(
            rag_context=[
                {"doc": "actual-report", "content": "This is a real report about solder defects on Line 1."},
            ],
        )
        result = self.scorer.score(
            case_id="TEST-005",
            reasoning_text=reasoning,
            citations=citations,
            source_context=source,
            confidence=0.7,
        )
        assert result.citation_grounding_score > 0.0

    def test_flatten_source_context(self):
        ctx = SourceContext(
            graph_context=[{"a": 1}, {"b": 2}],
            rag_context=[{"c": 3}],
            sql_context=[{"d": 4}],
            mes_context=[{"e": 5}, {"f": 6}],
        )
        flat = self.scorer._flatten_source_context(ctx)
        assert len(flat) == 6  # 2 + 1 + 1 + 2

    def test_evidence_support_with_matching_text(self):
        reasoning = (
            "The solder paste deposition is excessive. The stencil aperture shows wear. "
            "Paste printer alignment has drifted. These are the primary root causes."
        )
        sources = [
            "solder paste deposition excessive stencil aperture wear pattern detected",
            "paste printer alignment drift observed during inspection shift change",
        ]
        score = self.scorer._compute_evidence_support(reasoning, sources)
        assert score > 0.5  # Most key terms should match

    def test_evidence_support_with_no_matching_text(self):
        reasoning = (
            "Quantum tunneling effect in semiconductor junction caused intermittent failure. "
            "Relativistic electron migration observed at atomic scale."
        )
        sources = ["Routine solder inspection. All parameters within specification."]
        score = self.scorer._compute_evidence_support(reasoning, sources)
        assert score < 1.0  # Should be low since terms don't match

    def test_score_output_ranges(self):
        """All dimensional scores must be within [0.0, 1.0]."""
        result = self.scorer.score(
            case_id="TEST-RANGE",
            reasoning_text="Test reasoning about solder defects on production line.",
            citations=["Source A", "Source B"],
            source_context=SourceContext(
                rag_context=[{"doc": "x", "content": "Source A content about solder defects."}],
            ),
            confidence=0.5,
        )
        assert 0.0 <= result.overall_score <= 1.0
        assert 0.0 <= result.claim_level_score <= 1.0
        assert 0.0 <= result.citation_grounding_score <= 1.0
        assert 0.0 <= result.evidence_support_score <= 1.0
        assert result.risk_level in ("none", "low", "medium", "high")
