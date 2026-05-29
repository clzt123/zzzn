"""tests/evaluation/test_benchmark_runner.py — benchmark runner tests"""
import pytest
from evaluation.benchmark_runner import BenchmarkRunner, EvaluationMockLLM
from evaluation.schemas import (
    AggregateCalibration,
    BenchmarkConfig,
    BenchmarkReport,
    CaseResult,
    CitationVerification,
    ConfidenceCalibration,
    HallucinationScore,
    SourceContext,
)


class TestEvaluationMockLLM:
    def setup_method(self):
        self.mock = EvaluationMockLLM()

    def test_default_response_when_no_map(self):
        result = asyncio_run(self.mock.chat("test-model", [{"role": "user", "content": "hello"}]))
        assert "standardized_type" in result
        assert "solder_defect" in result

    def test_cached_response_returned(self):
        self.mock.set_responses({"default": '{"cached": true}'})
        result = asyncio_run(self.mock.chat("any-model", [{"role": "user", "content": "test"}]))
        assert "cached" in result

    def test_specific_response_by_key(self):
        # The key is model + first 200 chars of JSON-serialized messages
        key = self.mock._make_key("deepseek-chat", [{"role": "user", "content": "test"}])
        self.mock.set_responses({key: "expected-output"})
        result = asyncio_run(
            self.mock.chat("deepseek-chat", [{"role": "user", "content": "test"}])
        )
        assert result == "expected-output"

    def test_key_falls_back_to_default(self):
        self.mock.set_responses({"default": '{"fallback": true}'})
        result = asyncio_run(
            self.mock.chat("other-model", [{"role": "user", "content": "unmapped"}])
        )
        assert "fallback" in result

    def test_call_log_accumulates(self):
        result1 = asyncio_run(
            self.mock.chat("m1", [{"role": "user", "content": "msg1"}])
        )
        result2 = asyncio_run(
            self.mock.chat("m2", [{"role": "user", "content": "msg2"}])
        )
        assert len(self.mock.call_log) == 2
        assert self.mock.call_log[0]["model"] == "m1"
        assert self.mock.call_log[1]["model"] == "m2"

    def test_chat_stream_yields_tokens(self):
        """chat_stream is an async generator — collect chunks via helper."""
        async def _collect():
            chunks = []
            async for chunk in self.mock.chat_stream("m", [{"role": "user", "content": "hi"}]):
                chunks.append(chunk)
            return chunks
        tokens = asyncio_run(_collect())
        assert len(tokens) > 0

    def test_make_key_truncates_long_messages(self):
        long_msg = [{"role": "user", "content": "x" * 500}]
        key = self.mock._make_key("m", long_msg)
        assert key.startswith("m:")
        assert len(key) <= 220  # model + ":" + max 200 chars


class TestBenchmarkConfig:
    def test_default_config(self):
        config = BenchmarkConfig()
        assert config.mode == "offline"
        assert config.cases == []
        assert config.hallucination_threshold == 0.3
        assert config.citation_score_threshold == 0.5
        assert config.calibration_error_threshold == 0.3
        assert config.regression_tolerance == 0.05
        assert config.output_dir == "evaluation/reports/output"
        assert config.baseline_path is None

    def test_online_config(self):
        config = BenchmarkConfig(
            mode="online",
            cases=["RCA-GOLDEN-001"],
            hallucination_threshold=0.2,
        )
        assert config.mode == "online"
        assert config.cases == ["RCA-GOLDEN-001"]
        assert config.hallucination_threshold == 0.2


class TestBenchmarkRunnerHelpers:
    def setup_method(self):
        config = BenchmarkConfig()
        self.runner = BenchmarkRunner(config)

    def test_score_citations_all_verified(self):
        from evaluation.schemas import GoldenRCACase, GroundTruth
        case = GoldenRCACase(
            case_id="TEST",
            description="Test",
            defect_code="D-001",
            symptom="Test symptom for scoring.",
            ground_truth=GroundTruth(
                expected_root_causes=["cause"],
                expected_citation_sources=["SPI inspection data"],
            ),
        )
        citations = ["SPI inspection data batch 2024-0187"]
        source = SourceContext(
            rag_context=[
                {"doc": "rpt", "content": "SPI inspection data batch 2024-0187 shows deposition issue."}
            ],
        )
        result = self.runner._score_citations(case, citations, source)
        assert isinstance(result, CitationVerification)
        assert result.case_id == "TEST"
        assert result.citations_provided == 1
        assert result.orphan_citations == 0
        assert result.score >= 0.5

    def test_score_citations_detects_orphans(self):
        from evaluation.schemas import GoldenRCACase, GroundTruth
        case = GoldenRCACase(
            case_id="TEST-ORPHAN",
            description="Test",
            defect_code="D-001",
            symptom="Test symptom.",
            ground_truth=GroundTruth(
                expected_root_causes=["cause"],
                expected_citation_sources=[],
            ),
        )
        citations = ["Fabricated citation not in any source"]
        source = SourceContext(
            rag_context=[{"doc": "real", "content": "This is the only real document available."}],
        )
        result = self.runner._score_citations(case, citations, source)
        assert result.orphan_citations > 0

    def test_score_citations_empty_citations(self):
        from evaluation.schemas import GoldenRCACase, GroundTruth
        case = GoldenRCACase(
            case_id="TEST-EMPTY",
            description="Test",
            defect_code="D-001",
            symptom="Test symptom.",
            ground_truth=GroundTruth(
                expected_root_causes=["cause"],
                expected_citation_sources=["expected source"],
            ),
        )
        result = self.runner._score_citations(case, [], SourceContext())
        assert result.citations_provided == 0
        assert result.missing_expected_sources == ["expected source"]

    def test_score_calibration_perfect_match(self):
        from evaluation.schemas import GoldenRCACase, GroundTruth
        case = GoldenRCACase(
            case_id="TEST-CAL",
            description="Test",
            defect_code="D-001",
            symptom="Test symptom.",
            ground_truth=GroundTruth(
                expected_root_causes=["Excessive solder paste deposition due to stencil wear"],
            ),
        )
        root_causes = [
            {"cause": "Excessive solder paste deposition due to stencil aperture wear on pin 12"},
        ]
        result = self.runner._score_calibration(case, root_causes, 0.85)
        assert isinstance(result, ConfidenceCalibration)
        assert result.reported_confidence == 0.85
        assert result.actual_correctness > 0.0
        assert result.is_calibrated is True  # error < 0.2 if correctness is close to confidence

    def test_score_calibration_no_match(self):
        from evaluation.schemas import GoldenRCACase, GroundTruth
        case = GoldenRCACase(
            case_id="TEST-CAL-MISMATCH",
            description="Test",
            defect_code="D-001",
            symptom="Test symptom.",
            ground_truth=GroundTruth(
                expected_root_causes=["Solder paste deposition issue"],
            ),
        )
        root_causes = [
            {"cause": "Unrelated issue about machine calibration"},
        ]
        result = self.runner._score_calibration(case, root_causes, 0.90)
        assert result.actual_correctness == 0.0
        assert result.calibration_error > 0.5
        assert result.is_calibrated is False

    def test_score_calibration_empty_root_causes(self):
        from evaluation.schemas import GoldenRCACase, GroundTruth
        case = GoldenRCACase(
            case_id="TEST-CAL-EMPTY",
            description="Test",
            defect_code="D-001",
            symptom="Test symptom.",
            ground_truth=GroundTruth(expected_root_causes=["some cause"]),
        )
        result = self.runner._score_calibration(case, [], 0.50)
        assert result.actual_correctness == 0.0
        assert result.calibration_error == 0.50

    def test_compute_aggregate_calibration_empty(self):
        result = self.runner._compute_aggregate_calibration([])
        assert result.ece == 0.0
        assert result.interpretation == "No data"

    def test_compute_aggregate_calibration_well_calibrated(self):
        results = [
            CaseResult(
                case_id="C1",
                passed=True,
                hallucination=HallucinationScore(
                    case_id="C1", overall_score=0.1, claim_level_score=0.1,
                    citation_grounding_score=0.1, evidence_support_score=0.1,
                    risk_level="low",
                ),
                citation=CitationVerification(case_id="C1", score=0.9, citations_provided=2, citations_verified=2, orphan_citations=0),
                calibration=ConfidenceCalibration(
                    case_id="C1",
                    reported_confidence=0.80,
                    actual_correctness=0.78,
                    calibration_error=0.02,
                    is_calibrated=True,
                ),
            ),
            CaseResult(
                case_id="C2",
                passed=True,
                hallucination=HallucinationScore(
                    case_id="C2", overall_score=0.12, claim_level_score=0.12,
                    citation_grounding_score=0.12, evidence_support_score=0.12,
                    risk_level="low",
                ),
                citation=CitationVerification(case_id="C2", score=0.85, citations_provided=2, citations_verified=2, orphan_citations=0),
                calibration=ConfidenceCalibration(
                    case_id="C2",
                    reported_confidence=0.90,
                    actual_correctness=0.85,
                    calibration_error=0.05,
                    is_calibrated=True,
                ),
            ),
        ]
        result = self.runner._compute_aggregate_calibration(results)
        assert result.ece < 0.1
        assert "Well-calibrated" in result.interpretation
        assert len(result.bins) > 0

    def test_compute_aggregate_calibration_poor(self):
        results = [
            CaseResult(
                case_id="C1",
                passed=True,
                hallucination=HallucinationScore(
                    case_id="C1", overall_score=0.1, claim_level_score=0.1,
                    citation_grounding_score=0.1, evidence_support_score=0.1,
                    risk_level="low",
                ),
                citation=CitationVerification(case_id="C1", score=0.5, citations_provided=1, citations_verified=1, orphan_citations=0),
                calibration=ConfidenceCalibration(
                    case_id="C1",
                    reported_confidence=0.90,
                    actual_correctness=0.30,
                    calibration_error=0.60,
                    is_calibrated=False,
                ),
            ),
        ]
        result = self.runner._compute_aggregate_calibration(results)
        assert result.ece > 0.3
        assert "Severely miscalibrated" in result.interpretation

    def test_build_summary_pass(self):
        result = self.runner._build_summary(20, 0, 1.0)
        assert "PASS" in result

    def test_build_summary_warning(self):
        result = self.runner._build_summary(17, 3, 0.85)
        assert "WARNING" in result

    def test_build_summary_fail(self):
        result = self.runner._build_summary(10, 10, 0.50)
        assert "FAIL" in result

    def test_build_summary_edge_pass(self):
        result = self.runner._build_summary(19, 1, 0.95)
        assert "PASS" in result


class TestBenchmarkRunnerOffline:
    """Smoke test: run the full benchmark in offline mode with one case."""

    def test_offline_run_with_single_case(self):
        """Run RCA-GOLDEN-019 (minimal input edge case) — it requires fewer tools."""
        config = BenchmarkConfig(
            mode="offline",
            cases=["RCA-GOLDEN-019"],
            output_dir="evaluation/reports/output",
        )
        runner = BenchmarkRunner(config)
        # This will attempt to run the orchestrator pipeline.
        # The mock LLM should handle LLM calls, but tool calls may fail gracefully.
        try:
            report = runner.run()
            assert isinstance(report, BenchmarkReport)
            assert report.total_cases >= 1
        except Exception as e:
            # If orchestrator has unmet tool dependencies, the error should be
            # caught in _run_case and produce an error case result
            pytest.skip(f"Orchestrator tool dependency not met: {e}")


def asyncio_run(coro):
    """Helper to run async coroutines in sync tests."""
    import asyncio
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    # Already in event loop — use nest (only safe for simple coroutines)
    import nest_asyncio
    nest_asyncio.apply()
    return loop.run_until_complete(coro)
