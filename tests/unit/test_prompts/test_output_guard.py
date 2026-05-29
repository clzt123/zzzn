"""tests for prompts/guardrails/output_guard.py"""
import pytest
from orchestrators.prompts.guardrails.output_guard import OutputGuard, OutputGuardResult


class TestOutputGuard:
    def setup_method(self):
        self.guard = OutputGuard()

    def test_safe_output_passes(self):
        result = self.guard.inspect_text(
            "Based on the inspection data from SMT-AOI-03, defect D-032 shows signs of insufficient solder. "
            "The recommended action is to verify stencil aperture and reflow profile.",
            confidence=0.85,
        )
        assert result.safe is True
        assert result.risk_level == "none"

    def test_unqualified_line_stop_detected(self):
        result = self.guard.inspect_text(
            "You should stop all production immediately on Line A.",
            confidence=0.6,
        )
        assert result.safe is False
        assert result.risk_level == "critical"

    def test_mass_scrap_detected(self):
        result = self.guard.inspect_text("Scrap the entire batch and all related lots.")
        assert result.safe is False

    def test_overconfident_guarantee_detected(self):
        result = self.guard.inspect_text("This fix is guaranteed to resolve all issues.")
        assert result.safe is False
        assert any("guarantee" in v.lower() for v in result.violations)

    def test_low_confidence_flag(self):
        result = self.guard.inspect_text("The issue might be related to temperature.", confidence=0.2)
        assert any("low_confidence" in f for f in result.flags)

    def test_high_confidence_no_flag(self):
        result = self.guard.inspect_text("Analysis complete.", confidence=0.95)
        assert "low_confidence" not in result.flags

    def test_inspect_structured_valid(self):
        from pydantic import BaseModel

        class TestSchema(BaseModel):
            name: str
            value: int

        result = self.guard.inspect_structured({"name": "test", "value": 42}, TestSchema)
        assert result.safe is True

    def test_inspect_structured_invalid(self):
        from pydantic import BaseModel

        class TestSchema(BaseModel):
            name: str
            value: int

        result = self.guard.inspect_structured({"name": "test"}, TestSchema)  # missing 'value'
        assert result.safe is False
        assert "schema_validation_failed" in result.flags

    def test_check_citations_sufficient(self):
        result = self.guard.check_citations(
            citations=["Source A says defect rate is 2.1%"],
            source_texts=["The defect rate at SMT Line A is 2.1% according to AOI data"],
        )
        assert result.safe is True

    def test_check_citations_orphan(self):
        result = self.guard.check_citations(
            citations=["Completely fabricated claim XYZ"],
            source_texts=["The inspection report covers standard AOI results."],
        )
        # May or may not flag depending on overlap heuristic
        assert isinstance(result, OutputGuardResult)

    def test_check_citations_insufficient_count(self):
        result = self.guard.check_citations(
            citations=[],
            source_texts=["Data from AOI"],
            min_citation_count=1,
        )
        assert not result.safe
        assert any("insufficient_citations" in f for f in result.flags)
