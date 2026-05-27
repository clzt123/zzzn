"""evaluation/vendors/runner.py — vendor comparison benchmark runner

Usage:
    python -m evaluation.vendors.runner --vendors deepseek,openai,anthropic --mode offline
    python -m evaluation.vendors.runner --vendors deepseek --mode online --output-dir evaluation/reports/output
"""
from __future__ import annotations

import argparse
import asyncio
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from evaluation.golden_cases.cases.registry import GOLDEN_CASES, get_case
from evaluation.hallucination.scorer import HallucinationScorer
from evaluation.schemas import (
    CitationVerification,
    HallucinationScore,
    SourceContext,
)
from evaluation.vendors.models import (
    TokenUsageStats,
    VendorComparisonReport,
    VendorMetrics,
    VendorPricing,
)
from evaluation.vendors.registry import LLMVendorRegistry


class VendorComparisonRunner:
    """Runs golden cases against multiple vendors and compares results.

    Composite score weights:
        0.30 × pass_rate
        0.20 × (1 - hallucination_score)
        0.20 × citation_score
        0.15 × (1 / normalized_cost)
        0.15 × latency_score
    """

    COMPOSITE_WEIGHTS = {
        "pass_rate": 0.30,
        "hallucination": 0.20,
        "citation": 0.20,
        "cost": 0.15,
        "latency": 0.15,
    }

    def __init__(
        self,
        registry: LLMVendorRegistry,
        *,
        mode: str = "offline",
        output_dir: str = "evaluation/reports/output",
    ):
        self.registry = registry
        self.mode = mode
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.scorer = HallucinationScorer()
        self._mock_llm = None

    def _get_mock_llm(self):
        if self._mock_llm is None:
            from evaluation.benchmark_runner import EvaluationMockLLM
            self._mock_llm = EvaluationMockLLM()
        return self._mock_llm

    async def run_all(self) -> VendorComparisonReport:
        """Run all golden cases against all registered vendors."""
        report_id = f"VC-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
        vendor_names = sorted(self.registry.list_vendors())

        if not vendor_names:
            return VendorComparisonReport(
                report_id=report_id,
                summary="No vendors registered for comparison",
                mode=self.mode,
            )

        all_metrics: dict[str, VendorMetrics] = {}
        all_pricing: dict[str, VendorPricing] = {}

        for vendor_name in vendor_names:
            adapter = self.registry.get(vendor_name)
            metrics = await self._benchmark_vendor(adapter)
            all_metrics[vendor_name] = metrics
            all_pricing[vendor_name] = adapter.get_pricing()

        # Rank by composite score
        ranking = sorted(
            all_metrics.keys(),
            key=lambda v: all_metrics[v].composite_score,
            reverse=True,
        )

        return VendorComparisonReport(
            report_id=report_id,
            benchmark_report_id=None,
            vendors_compared=vendor_names,
            metrics=all_metrics,
            ranking=ranking,
            pricing=all_pricing,
            summary=self._build_summary(all_metrics, ranking),
            mode=self.mode,
        )

    async def _benchmark_vendor(self, adapter) -> VendorMetrics:
        """Run all golden cases against a single vendor adapter."""
        case_ids = [c.case_id for c in GOLDEN_CASES]
        cases = [get_case(cid) for cid in case_ids]
        cases = [c for c in cases if c is not None]

        total_latency = 0.0
        latencies: list[float] = []
        passed = 0
        hallucination_scores: list[float] = []
        citation_scores: list[float] = []
        calibration_errors: list[float] = []
        total_input_tokens = 0
        total_output_tokens = 0
        total_cost = 0.0

        pricing = adapter.get_pricing()

        for case in cases:
            start = time.perf_counter()

            try:
                if self.mode == "offline":
                    mock = self._get_mock_llm()
                    reasoning = await mock.chat(
                        adapter.model_name,
                        [{"role": "user", "content": case.symptom}],
                    )
                    citations = []
                    confidence = 0.7
                else:
                    response = await adapter.chat(
                        [{"role": "user", "content": case.symptom}],
                    )
                    reasoning = response
                    citations = []
                    confidence = 0.8

                latency_ms = (time.perf_counter() - start) * 1000
                latencies.append(latency_ms)
                total_latency += latency_ms

                # Estimate token usage
                input_tokens = adapter.get_token_count(case.symptom)
                output_tokens = adapter.get_token_count(reasoning)
                total_input_tokens += input_tokens
                total_output_tokens += output_tokens

                input_cost = (input_tokens / 1_000_000) * pricing.input_cost_per_1m_tokens
                output_cost = (output_tokens / 1_000_000) * pricing.output_cost_per_1m_tokens
                total_cost += input_cost + output_cost

                # Score hallucination
                source = SourceContext()
                hall_score = self.scorer.score(
                    case_id=case.case_id,
                    reasoning_text=reasoning,
                    citations=citations,
                    source_context=source,
                    confidence=confidence,
                )
                hallucination_scores.append(hall_score.overall_score)

                # Citation score (simplified in vendor comparison)
                cit_score = CitationVerification(
                    case_id=case.case_id,
                    citations_provided=len(citations),
                    citations_verified=len(citations),
                    orphan_citations=0,
                    score=1.0 if not case.ground_truth.expected_citation_sources else 0.7,
                )
                citation_scores.append(cit_score.score)

                # Calibration
                cal_error = abs(confidence - 0.7)
                calibration_errors.append(cal_error)

                threshold = 0.3
                if hall_score.overall_score <= threshold and cit_score.score >= 0.5 and cal_error <= 0.3:
                    passed += 1

            except Exception:
                latency_ms = (time.perf_counter() - start) * 1000
                latencies.append(latency_ms)
                total_latency += latency_ms
                hallucination_scores.append(1.0)
                citation_scores.append(0.0)
                calibration_errors.append(1.0)

        n = len(cases)
        pass_rate = passed / n if n > 0 else 0.0
        avg_hallu = sum(hallucination_scores) / n if n > 0 else 0.0
        avg_cit = sum(citation_scores) / n if n > 0 else 0.0
        avg_ece = sum(calibration_errors) / n if n > 0 else 0.0

        sorted_latencies = sorted(latencies)
        avg_lat = total_latency / n if n > 0 else 0.0
        p95_lat = sorted_latencies[int(n * 0.95)] if n > 0 else 0.0
        p99_lat = sorted_latencies[int(n * 0.99)] if n > 0 else 0.0

        composite = self._compute_composite(
            pass_rate=pass_rate,
            hallucination=avg_hallu,
            citation=avg_cit,
            total_cost=total_cost,
            avg_latency_ms=avg_lat,
            max_cost=max(v.get_pricing().output_cost_per_1m_tokens for v in [adapter]),
            max_latency=60000.0,
        )

        return VendorMetrics(
            vendor_name=adapter.vendor_name,
            model_name=adapter.model_name,
            total_cases=n,
            pass_rate=round(pass_rate, 4),
            hallucination_score=round(avg_hallu, 4),
            citation_score=round(avg_cit, 4),
            calibration_ece=round(avg_ece, 4),
            composite_score=round(composite, 4),
            latency_avg_ms=round(avg_lat, 2),
            latency_p95_ms=round(p95_lat, 2),
            latency_p99_ms=round(p99_lat, 2),
            total_cost_usd=round(total_cost, 6),
            total_tokens=total_input_tokens + total_output_tokens,
            token_usage=TokenUsageStats(
                prompt_tokens=total_input_tokens,
                completion_tokens=total_output_tokens,
                total_tokens=total_input_tokens + total_output_tokens,
                cost_usd=round(total_cost, 6),
            ),
        )

    def _compute_composite(
        self,
        pass_rate: float,
        hallucination: float,
        citation: float,
        total_cost: float,
        avg_latency_ms: float,
        max_cost: float,
        max_latency: float,
    ) -> float:
        w = self.COMPOSITE_WEIGHTS

        normalized_cost = min(total_cost / max(max_cost, 0.001), 1.0)
        cost_score = 1.0 - normalized_cost

        normalized_latency = min(avg_latency_ms / max(max_latency, 1.0), 1.0)
        latency_score = 1.0 - normalized_latency

        return (
            w["pass_rate"] * pass_rate
            + w["hallucination"] * (1.0 - hallucination)
            + w["citation"] * citation
            + w["cost"] * cost_score
            + w["latency"] * latency_score
        )

    def _build_summary(
        self, metrics: dict[str, VendorMetrics], ranking: list[str]
    ) -> str:
        lines = [f"Vendor comparison across {len(ranking)} vendors:"]
        for i, vendor_name in enumerate(ranking):
            m = metrics[vendor_name]
            lines.append(
                f"  #{i + 1} {vendor_name} ({m.model_name}): "
                f"composite={m.composite_score:.3f}, "
                f"pass_rate={m.pass_rate:.1%}, "
                f"hallucination={m.hallucination_score:.3f}"
            )
        return "\n".join(lines)

    def export_report(self, report: VendorComparisonReport) -> str:
        """Export vendor comparison report as JSON."""
        filepath = self.output_dir / "vendor-comparison.json"
        data = report.model_dump(mode="json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        return str(filepath)


def main():
    parser = argparse.ArgumentParser(description="LLM Vendor Comparison Runner")
    parser.add_argument(
        "--vendors", type=str, default="deepseek,openai,anthropic",
        help="Comma-separated vendor names to compare",
    )
    parser.add_argument(
        "--mode", choices=["offline", "online"], default="offline",
        help="Comparison mode (default: offline)",
    )
    parser.add_argument(
        "--output-dir", type=str, default="evaluation/reports/output",
        help="Output directory for reports",
    )
    args = parser.parse_args()

    vendor_list = [v.strip() for v in args.vendors.split(",") if v.strip()]
    registry = LLMVendorRegistry()

    # Register adapters based on requested vendors
    for vendor_name in vendor_list:
        if vendor_name == "deepseek":
            from evaluation.vendors.adapters.deepseek import DeepSeekVendorAdapter
            registry.register("deepseek", DeepSeekVendorAdapter())
        elif vendor_name == "openai":
            from evaluation.vendors.adapters.openai_adapter import OpenAIVendorAdapter
            registry.register("openai", OpenAIVendorAdapter())
        elif vendor_name == "anthropic":
            from evaluation.vendors.adapters.anthropic_adapter import AnthropicVendorAdapter
            registry.register("anthropic", AnthropicVendorAdapter())
        else:
            print(f"Unknown vendor: {vendor_name}, skipping")

    if not registry.list_vendors():
        print("No valid vendors specified. Available: deepseek, openai, anthropic")
        return 1

    runner = VendorComparisonRunner(
        registry, mode=args.mode, output_dir=args.output_dir,
    )

    print(f"Running vendor comparison in {args.mode} mode...")
    print(f"Vendors: {registry.list_vendors()}")

    report = asyncio.run(runner.run_all())

    json_path = runner.export_report(report)
    print(f"\n{'=' * 60}")
    print(report.summary)
    print(f"\nReport: {json_path}")

    return 0


if __name__ == "__main__":
    exit(main())
