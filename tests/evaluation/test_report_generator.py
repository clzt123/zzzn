"""tests/evaluation/test_report_generator.py — report generation tests"""
import json
import tempfile
from pathlib import Path

import pytest
from evaluation.reports.generator import ReportGenerator
from evaluation.schemas import (
    AggregateCalibration,
    BenchmarkReport,
    CaseResult,
    CitationVerification,
    ConfidenceCalibration,
    HallucinationScore,
)


def _make_sample_report() -> BenchmarkReport:
    """Build a realistic BenchmarkReport for export testing."""
    case_results = [
        CaseResult(
            case_id="RCA-GOLDEN-001",
            passed=True,
            hallucination=HallucinationScore(
                case_id="RCA-GOLDEN-001",
                overall_score=0.15,
                claim_level_score=0.10,
                citation_grounding_score=0.05,
                evidence_support_score=0.20,
                hallucinated_claims=["claim A"],
                grounded_claims=["claim B", "claim C"],
                risk_level="low",
            ),
            citation=CitationVerification(
                case_id="RCA-GOLDEN-001",
                citations_provided=3,
                citations_verified=3,
                orphan_citations=0,
                missing_expected_sources=[],
                score=0.95,
            ),
            calibration=ConfidenceCalibration(
                case_id="RCA-GOLDEN-001",
                reported_confidence=0.75,
                actual_correctness=0.70,
                calibration_error=0.05,
                is_calibrated=True,
            ),
            latency_ms=245.5,
        ),
        CaseResult(
            case_id="RCA-GOLDEN-002",
            passed=False,
            hallucination=HallucinationScore(
                case_id="RCA-GOLDEN-002",
                overall_score=0.45,
                claim_level_score=0.40,
                citation_grounding_score=0.30,
                evidence_support_score=0.50,
                hallucinated_claims=["claim D", "claim E"],
                grounded_claims=["claim F"],
                risk_level="medium",
            ),
            citation=CitationVerification(
                case_id="RCA-GOLDEN-002",
                citations_provided=2,
                citations_verified=1,
                orphan_citations=1,
                missing_expected_sources=["stencil inspection record"],
                score=0.50,
            ),
            calibration=ConfidenceCalibration(
                case_id="RCA-GOLDEN-002",
                reported_confidence=0.90,
                actual_correctness=0.40,
                calibration_error=0.50,
                is_calibrated=False,
            ),
            latency_ms=312.0,
        ),
    ]
    return BenchmarkReport(
        report_id="RCA-EVAL-20250101-120000-abc12345",
        total_cases=2,
        passed_cases=1,
        failed_cases=1,
        pass_rate=0.5,
        aggregate_hallucination_score=0.30,
        aggregate_citation_score=0.725,
        aggregate_calibration=AggregateCalibration(
            ece=0.275,
            mce=0.50,
            interpretation="Poorly calibrated.",
        ),
        case_results=case_results,
        summary="WARNING — 1/2 cases failed.",
    )


class TestReportGenerator:
    def setup_method(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.generator = ReportGenerator(output_dir=self.tmp_dir)

    def test_generate_report_id_format(self):
        rid = self.generator.generate_report_id()
        assert rid.startswith("RCA-EVAL-")
        parts = rid.split("-")
        assert len(parts) >= 4  # RCA-EVAL-YYYYMMDD-HHMMSS-xxxxxxxx

    def test_generate_report_id_unique(self):
        ids = {self.generator.generate_report_id() for _ in range(10)}
        assert len(ids) == 10

    def test_export_json_creates_file(self):
        report = _make_sample_report()
        path = self.generator.export_json(report)
        assert Path(path).exists()
        assert path.endswith(".json")
        assert report.report_id in path

    def test_export_json_is_valid_json(self):
        report = _make_sample_report()
        path = self.generator.export_json(report)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["report_id"] == report.report_id
        assert data["total_cases"] == 2
        assert data["pass_rate"] == 0.5
        assert len(data["case_results"]) == 2

    def test_export_json_preserves_schema_fields(self):
        report = _make_sample_report()
        path = self.generator.export_json(report)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "aggregate_hallucination_score" in data
        assert "aggregate_citation_score" in data
        assert "aggregate_calibration" in data
        assert "ece" in data["aggregate_calibration"]
        assert "mce" in data["aggregate_calibration"]
        assert "interpretation" in data["aggregate_calibration"]

    def test_export_markdown_creates_file(self):
        report = _make_sample_report()
        path = self.generator.export_markdown(report)
        assert Path(path).exists()
        assert path.endswith(".md")

    def test_export_markdown_contains_key_sections(self):
        report = _make_sample_report()
        path = self.generator.export_markdown(report)
        content = Path(path).read_text(encoding="utf-8")
        assert "Executive Summary" in content
        assert "Hallucination Analysis" in content
        assert "Citation Verification" in content
        assert "Confidence Calibration" in content
        assert report.report_id in content
        assert "RCA-GOLDEN-001" in content
        assert "RCA-GOLDEN-002" in content
        assert "0.50" in content  # pass rate

    def test_export_markdown_handles_regression_section(self):
        report = _make_sample_report()
        from evaluation.schemas import RegressionResult
        report.regression = RegressionResult(
            baseline_commit="abc123def456",
            current_commit="fed654cba321",
            regressions_detected=True,
            degraded_metrics=[
                {"metric": "pass_rate", "current": 0.5, "baseline": 0.95, "delta_pct": -47.37},
            ],
            summary="REGRESSION: pass_rate degraded.",
        )
        path = self.generator.export_markdown(report)
        content = Path(path).read_text(encoding="utf-8")
        assert "Regression Analysis" in content
        assert "REGRESSION" in content

    def test_empty_report_exports(self):
        report = BenchmarkReport(
            report_id="EMPTY-REPORT",
            summary="No cases run.",
        )
        json_path = self.generator.export_json(report)
        md_path = self.generator.export_markdown(report)
        assert Path(json_path).exists()
        assert Path(md_path).exists()
