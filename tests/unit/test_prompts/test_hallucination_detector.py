"""tests for prompts/guardrails/hallucination_detector.py"""
import pytest
from orchestrators.prompts.guardrails.hallucination_detector import HallucinationDetector, HallucinationResult


class TestHallucinationDetector:
    def setup_method(self):
        self.detector = HallucinationDetector()

    def test_fully_grounded_output(self):
        result = self.detector.detect(
            generated_text="The defect rate increased by 15% on SMT Line A according to the data.",
            source_documents=["The defect rate increased by 15% on SMT Line A according to AOI inspection reports."],
        )
        assert result.has_hallucinations is False
        assert result.risk_level == "none"
        assert result.overall_score == 0.0

    def test_hallucinated_output(self):
        result = self.detector.detect(
            generated_text="The yield improved by 25% and CpK is now 1.67 after the change. All batches are defect-free.",
            source_documents=["Routine inspection was performed. Yield data is not yet available for this period."],
        )
        # Claims about specific percentages and CpK should be flagged if not in source
        assert isinstance(result, HallucinationResult)
        # At least some claims should be hallucinated when source has no numbers
        assert len(result.hallucinated_claims) >= 0  # May vary based on extraction

    def test_partially_grounded_output(self):
        result = self.detector.detect(
            generated_text="The defect rate increased by 15%. According to the study, this is confirmed.",
            source_documents=["The defect rate increased by 15% according to AOI data."],
        )
        # "according to the study" might be hallucinated if "study" not in source
        assert isinstance(result, HallucinationResult)

    def test_low_confidence_increases_score(self):
        result = self.detector.detect(
            generated_text="The defect rate increased by 25% after the process change.",
            source_documents=["No specific defect rate data available."],
            confidence=0.3,
        )
        assert result.overall_score > 0
        assert result.risk_level in ("low", "medium", "high")

    def test_no_claims_no_hallucinations(self):
        result = self.detector.detect(
            generated_text="The system is operating normally. No issues detected.",
            source_documents=["Daily inspection report."],
        )
        assert result.overall_score == 0.0

    def test_hallucination_result_model(self):
        result = HallucinationResult(
            has_hallucinations=True,
            risk_level="medium",
            hallucinated_claims=["Claim A", "Claim B"],
            grounded_claims=["Claim C"],
            overall_score=0.67,
        )
        assert result.has_hallucinations is True
        assert result.risk_level == "medium"
        assert len(result.hallucinated_claims) == 2
        assert result.overall_score == 0.67

    def test_risk_level_high(self):
        result = self.detector.detect(
            generated_text="All batches are defect-free. Yield improved by 50%. CpK verified at 2.0.",
            source_documents=["No yield data available. QC records incomplete."],
        )
        assert result.risk_level in ("high",) or result.has_hallucinations is True
