"""evaluation/benchmark_runner.py — main entry point for RCA evaluation benchmark

Usage:
    python -m evaluation.benchmark_runner --mode offline
    python -m evaluation.benchmark_runner --mode online --cases RCA-GOLDEN-001,RCA-GOLDEN-002
    python -m evaluation.benchmark_runner --baseline reports/output/latest.json

Modes:
    offline: Deterministic — uses mock LLM and mock tools. Same inputs = same scores.
    online:  Live — uses real DeepSeek API through LLMService. For production quality monitoring.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import time

from evaluation.golden_cases.cases.registry import GOLDEN_CASES, get_case
from evaluation.hallucination.scorer import HallucinationScorer
from evaluation.regression.detector import RegressionDetector
from evaluation.reports.generator import ReportGenerator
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
from orchestrators.rca_orchestrator.orchestrator import RCAOrchestrator
from services.llm_service import LLMService
from services.model_router import ModelRouter
from tools.registry import ToolExecutionContext


class EvaluationMockLLM:
    """Deterministic mock LLM for offline benchmark mode.

    Returns pre-recorded responses keyed by a hash of (model, first 200 chars of messages).
    This ensures deterministic replay: the same input always produces the same output.
    """

    def __init__(self, response_map: dict[str, str] | None = None):
        self._map = response_map or {}
        self.call_log: list[dict] = []

    def set_responses(self, response_map: dict[str, str]) -> None:
        self._map = response_map

    async def chat(self, model: str, messages: list[dict], **kwargs) -> str:
        key = self._make_key(model, messages)
        self.call_log.append({"model": model, "key": key, "messages": messages})
        if key in self._map:
            return self._map[key]
        if "default" in self._map:
            return self._map["default"]
        return (
            '{"standardized_type": "solder_defect", "confidence": 0.7, '
            '"reasoning": "Mock normalization — no real LLM call in offline mode."}'
        )

    def _make_key(self, model: str, messages: list[dict]) -> str:
        content = json.dumps(messages)[:200]
        return f"{model}:{content}"

    async def chat_stream(self, model: str, messages: list[dict], **kwargs):
        response = await self.chat(model, messages, **kwargs)
        for chunk in response.split():
            yield chunk + " "


class BenchmarkRunner:
    """Execute RCA evaluation benchmarks.

    Offline mode: Uses mock LLM + mock tools for deterministic scoring.
    Online mode: Uses real LLMService + real tools for live quality monitoring.
    """

    def __init__(self, config: BenchmarkConfig):
        self.config = config
        self.scorer = HallucinationScorer()
        self.detector = RegressionDetector(tolerance=config.regression_tolerance)
        self.reporter = ReportGenerator(output_dir=config.output_dir)
        self._mock_llm = EvaluationMockLLM()

    def run(self) -> BenchmarkReport:
        """Execute the benchmark synchronously (wraps async run)."""
        return asyncio.run(self.run_async())

    async def run_async(self) -> BenchmarkReport:
        """Execute benchmark asynchronously."""
        report_id = self.reporter.generate_report_id()
        case_ids = self.config.cases or [c.case_id for c in GOLDEN_CASES]
        cases = [get_case(cid) for cid in case_ids]
        cases = [c for c in cases if c is not None]

        results: list[CaseResult] = []
        for case in cases:
            result = await self._run_case(case)
            results.append(result)

        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed
        pass_rate = passed / len(results) if results else 0.0

        avg_hallucination = (
            sum(r.hallucination.overall_score for r in results) / len(results)
            if results
            else 0.0
        )
        avg_citation = (
            sum(r.citation.score for r in results) / len(results) if results else 0.0
        )

        calibration = self._compute_aggregate_calibration(results)

        report = BenchmarkReport(
            report_id=report_id,
            total_cases=len(results),
            passed_cases=passed,
            failed_cases=failed,
            pass_rate=pass_rate,
            aggregate_hallucination_score=round(avg_hallucination, 4),
            aggregate_citation_score=round(avg_citation, 4),
            aggregate_calibration=calibration,
            case_results=results,
            summary=self._build_summary(passed, failed, pass_rate),
        )

        if self.config.baseline_path:
            report.regression = self.detector.compare(
                report, self.config.baseline_path
            )

        return report

    async def _run_case(self, case) -> CaseResult:
        """Run a single golden case through the RCA pipeline."""
        errors: list[str] = []
        start = time.perf_counter()

        try:
            if self.config.mode == "offline":
                raw_output = await self._run_offline(case)
            else:
                raw_output = await self._run_online(case)
        except Exception as e:
            errors.append(str(e))
            raw_output = {}
            latency_ms = (time.perf_counter() - start) * 1000
            return CaseResult(
                case_id=case.case_id,
                passed=False,
                hallucination=HallucinationScore(
                    case_id=case.case_id,
                    overall_score=1.0,
                    claim_level_score=1.0,
                    citation_grounding_score=1.0,
                    evidence_support_score=1.0,
                    risk_level="high",
                ),
                citation=CitationVerification(
                    case_id=case.case_id,
                    citations_provided=0,
                    citations_verified=0,
                    orphan_citations=0,
                    score=0.0,
                ),
                calibration=ConfidenceCalibration(
                    case_id=case.case_id,
                    reported_confidence=0.0,
                    actual_correctness=0.0,
                    calibration_error=1.0,
                    is_calibrated=False,
                ),
                latency_ms=latency_ms,
                errors=errors,
            )

        latency_ms = (time.perf_counter() - start) * 1000

        reasoning_text = raw_output.get("reasoning_result", "")
        citations = raw_output.get("citations", [])
        root_causes = raw_output.get("root_causes", [])
        confidence = raw_output.get("confidence", 0.0)

        source_context = SourceContext(
            graph_context=raw_output.get("graph_context", []),
            rag_context=raw_output.get("rag_context", []),
            sql_context=raw_output.get("sql_context", []),
            mes_context=raw_output.get("mes_context", []),
        )

        hall_score = self.scorer.score(
            case_id=case.case_id,
            reasoning_text=reasoning_text,
            citations=citations,
            source_context=source_context,
            confidence=confidence,
        )

        cit_score = self._score_citations(case, citations, source_context)
        cal_score = self._score_calibration(case, root_causes, confidence)

        passed = (
            hall_score.overall_score <= self.config.hallucination_threshold
            and cit_score.score >= self.config.citation_score_threshold
            and cal_score.calibration_error <= self.config.calibration_error_threshold
        )

        return CaseResult(
            case_id=case.case_id,
            passed=passed,
            hallucination=hall_score,
            citation=cit_score,
            calibration=cal_score,
            latency_ms=round(latency_ms, 2),
            raw_output=raw_output,
            errors=errors,
        )

    async def _run_offline(self, case) -> dict:
        """Run with mock LLM for deterministic output."""
        llm = self._mock_llm
        router = ModelRouter()
        orch = RCAOrchestrator(llm_service=llm, model_router=router)

        initial_state = {
            "defect_code": case.defect_code,
            "symptom": case.symptom,
            "station": case.station or "",
            "production_line": case.production_line or "",
            "material_batch": case.material_batch or "",
            "equipment_id": case.equipment_id or "",
        }
        context = ToolExecutionContext(
            user_id="eval_benchmark",
            factory_id="evaluation",
            user_roles=[],
        )
        return await orch.run(initial_state, context)

    async def _run_online(self, case) -> dict:
        """Run with real LLMService for live quality monitoring."""
        llm = LLMService()
        router = ModelRouter()
        orch = RCAOrchestrator(llm_service=llm, model_router=router)

        initial_state = {
            "defect_code": case.defect_code,
            "symptom": case.symptom,
            "station": case.station or "",
            "production_line": case.production_line or "",
            "material_batch": case.material_batch or "",
            "equipment_id": case.equipment_id or "",
        }
        context = ToolExecutionContext(
            user_id="eval_benchmark",
            factory_id="evaluation",
            user_roles=[],
        )
        return await orch.run(initial_state, context)

    def _score_citations(
        self, case, citations: list[str], source_context: SourceContext
    ) -> CitationVerification:
        """Score citation quality against ground truth."""
        source_texts = self.scorer._flatten_source_context(source_context)

        orphan = 0
        for citation in citations:
            found = any(
                citation.lower()[:20] in src.lower() or src.lower()[:20] in citation.lower()
                for src in source_texts
            )
            if not found:
                orphan += 1

        verified = len(citations) - orphan

        expected = case.ground_truth.expected_citation_sources
        missing = [
            src for src in expected if not any(src.lower() in c.lower() for c in citations)
        ]

        total = len(citations) if citations else (1 if expected else 0)
        score = verified / max(total, 1)

        return CitationVerification(
            case_id=case.case_id,
            citations_provided=len(citations),
            citations_verified=verified,
            orphan_citations=orphan,
            missing_expected_sources=missing,
            score=round(score, 4),
        )

    def _score_calibration(
        self, case, root_causes: list[dict], confidence: float
    ) -> ConfidenceCalibration:
        """Score confidence calibration against ground truth."""
        expected_causes = [ec.lower() for ec in case.ground_truth.expected_root_causes]

        if not root_causes:
            actual_correctness = 0.0
        else:
            stopwords = {
                "the", "a", "an", "in", "on", "at", "to", "for", "of", "and", "or",
                "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
                "do", "does", "did", "will", "would", "shall", "should", "may", "might",
                "must", "can", "could",
            }
            matches = 0
            for rc in root_causes:
                cause_text = rc.get("cause", "").lower()
                for expected in expected_causes:
                    expected_keywords = set(expected.lower().split()) - stopwords
                    cause_keywords = set(cause_text.split())
                    overlap = expected_keywords & cause_keywords
                    if len(overlap) >= 3:
                        matches += 1
                        break

            actual_correctness = min(1.0, matches / max(len(expected_causes), 1))

        error = abs(confidence - actual_correctness)
        is_calibrated = error < 0.2

        return ConfidenceCalibration(
            case_id=case.case_id,
            reported_confidence=confidence,
            actual_correctness=round(actual_correctness, 4),
            calibration_error=round(error, 4),
            is_calibrated=is_calibrated,
        )

    def _compute_aggregate_calibration(
        self, results: list[CaseResult]
    ) -> AggregateCalibration:
        """Compute aggregate calibration metrics."""
        if not results:
            return AggregateCalibration(interpretation="No data")

        errors = [r.calibration.calibration_error for r in results]
        ece = sum(errors) / len(errors)
        mce = max(errors)

        if ece < 0.1:
            interp = "Well-calibrated. Model confidence reliably reflects correctness."
        elif ece < 0.2:
            interp = "Moderately calibrated. Minor over/under-confidence detected."
        elif ece < 0.3:
            interp = "Poorly calibrated. Model is systematically over or under-confident."
        else:
            interp = "Severely miscalibrated. Do not rely on model confidence scores."

        bins = [0.0, 0.3, 0.5, 0.7, 0.9, 1.0]
        bin_data = []
        for i in range(len(bins) - 1):
            low, high = bins[i], bins[i + 1]
            bucket = [
                r for r in results if low <= r.calibration.reported_confidence < high
            ]
            if bucket:
                avg_acc = (
                    sum(r.calibration.actual_correctness for r in bucket) / len(bucket)
                )
                avg_conf = (
                    sum(r.calibration.reported_confidence for r in bucket) / len(bucket)
                )
                bin_data.append({
                    "bin": f"{low:.1f}-{high:.1f}",
                    "count": len(bucket),
                    "avg_confidence": round(avg_conf, 4),
                    "avg_accuracy": round(avg_acc, 4),
                    "gap": round(avg_conf - avg_acc, 4),
                })

        return AggregateCalibration(
            bins=bin_data,
            ece=round(ece, 4),
            mce=round(mce, 4),
            interpretation=interp,
        )

    def _build_summary(self, passed: int, failed: int, pass_rate: float) -> str:
        total = passed + failed
        if pass_rate >= 0.95:
            return f"PASS — {passed}/{total} cases passed ({pass_rate:.1%}). RCA quality within acceptable thresholds."
        elif pass_rate >= 0.80:
            return f"WARNING — {failed}/{total} cases failed. Review degraded cases before next release."
        else:
            return f"FAIL — {failed}/{total} cases failed ({pass_rate:.1%}). RCA quality below acceptable threshold. Investigate before proceeding."


def main():
    parser = argparse.ArgumentParser(description="RCA Evaluation Benchmark Runner")
    parser.add_argument(
        "--mode", choices=["offline", "online"], default="offline",
        help="Benchmark mode (default: offline)",
    )
    parser.add_argument(
        "--cases", type=str, default="",
        help="Comma-separated case IDs to run (default: all)",
    )
    parser.add_argument(
        "--baseline", type=str, default="",
        help="Path to baseline JSON for regression detection",
    )
    parser.add_argument(
        "--output-dir", type=str, default="evaluation/reports/output",
        help="Output directory for reports",
    )
    parser.add_argument(
        "--hallucination-threshold", type=float, default=0.3,
        help="Max hallucination score (0-1)",
    )
    parser.add_argument(
        "--citation-threshold", type=float, default=0.5,
        help="Min citation score (0-1)",
    )
    parser.add_argument(
        "--calibration-threshold", type=float, default=0.3,
        help="Max calibration error",
    )
    parser.add_argument(
        "--regression-tolerance", type=float, default=0.05,
        help="Max allowed metric degradation",
    )
    args = parser.parse_args()

    case_list = (
        [c.strip() for c in args.cases.split(",") if c.strip()]
        if args.cases
        else []
    )

    config = BenchmarkConfig(
        mode=args.mode,
        cases=case_list,
        hallucination_threshold=args.hallucination_threshold,
        citation_score_threshold=args.citation_threshold,
        calibration_error_threshold=args.calibration_threshold,
        regression_tolerance=args.regression_tolerance,
        output_dir=args.output_dir,
        baseline_path=args.baseline or None,
    )

    runner = BenchmarkRunner(config)
    print(f"Running RCA benchmark in {config.mode} mode...")
    print(f"Cases: {config.cases if config.cases else 'ALL'}")

    report = runner.run()

    json_path = runner.reporter.export_json(report)
    md_path = runner.reporter.export_markdown(report)

    print(f"\n{'=' * 60}")
    print(f"Report ID: {report.report_id}")
    print(f"Pass Rate: {report.passed_cases}/{report.total_cases} ({report.pass_rate:.1%})")
    print(f"Hallucination Score: {report.aggregate_hallucination_score:.4f}")
    print(f"Citation Score: {report.aggregate_citation_score:.4f}")
    print(f"ECE: {report.aggregate_calibration.ece:.4f}")
    if report.regression:
        print(f"Regressions: {'YES' if report.regression.regressions_detected else 'None'}")
        print(report.regression.summary)
    print(f"\nJSON: {json_path}")
    print(f"Markdown: {md_path}")

    return 0 if report.pass_rate >= 0.8 else 1


if __name__ == "__main__":
    exit(main())
