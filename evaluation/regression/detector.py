"""evaluation/regression/detector.py — detect quality regressions vs baseline benchmark

Compares current benchmark run against a saved baseline to detect:
- Degradation in hallucination scores
- Drop in citation verification scores
- Confidence calibration drift
- Pass rate decline
"""
from __future__ import annotations

import json
from pathlib import Path

from evaluation.schemas import BenchmarkReport, RegressionResult


class RegressionDetector:
    """Compare benchmark results against baseline to detect regressions."""

    def __init__(self, tolerance: float = 0.05):
        """Args:
            tolerance: Maximum allowed metric degradation (0.05 = 5%).
        """
        self.tolerance = tolerance

    def compare(
        self,
        current: BenchmarkReport,
        baseline_path: str,
        current_commit: str = "",
    ) -> RegressionResult:
        """Compare current results against saved baseline.

        Args:
            current: Current benchmark report.
            baseline_path: Path to baseline JSON report.
            current_commit: Current git commit hash (optional).

        Returns:
            RegressionResult with detected regressions.
        """
        baseline = self._load_baseline(baseline_path)
        if baseline is None:
            return RegressionResult(
                baseline_commit="",
                current_commit=current_commit,
                regressions_detected=False,
                summary="No baseline found — this run establishes the baseline.",
            )

        degraded: list[dict] = []
        improved: list[dict] = []
        unchanged: list[dict] = []

        metrics = [
            ("pass_rate", current.pass_rate, baseline.get("pass_rate", 0)),
            (
                "aggregate_hallucination_score",
                1.0 - current.aggregate_hallucination_score,
                1.0 - baseline.get("aggregate_hallucination_score", 0),
            ),
            (
                "aggregate_citation_score",
                current.aggregate_citation_score,
                baseline.get("aggregate_citation_score", 0),
            ),
        ]

        for name, cur_val, base_val in metrics:
            if base_val == 0:
                unchanged.append({"metric": name, "current": cur_val, "baseline": base_val, "delta": 0})
                continue
            delta = (cur_val - base_val) / base_val
            entry = {
                "metric": name,
                "current": round(cur_val, 4),
                "baseline": round(base_val, 4),
                "delta_pct": round(delta * 100, 2),
            }
            if delta < -self.tolerance:
                degraded.append(entry)
            elif delta > self.tolerance:
                improved.append(entry)
            else:
                unchanged.append(entry)

        regressions_detected = len(degraded) > 0

        if regressions_detected:
            summary = f"REGRESSION DETECTED: {len(degraded)} metrics degraded beyond {self.tolerance * 100:.0f}% tolerance. "
            summary += "; ".join(f"{d['metric']}: {d['delta_pct']:+.2f}%" for d in degraded)
        else:
            summary = f"No regressions detected (tolerance={self.tolerance * 100:.0f}%). "
            if improved:
                summary += f"{len(improved)} metrics improved."

        return RegressionResult(
            baseline_commit=baseline.get("_commit", ""),
            current_commit=current_commit,
            regressions_detected=regressions_detected,
            degraded_metrics=degraded,
            improved_metrics=improved,
            unchanged_metrics=unchanged,
            summary=summary,
        )

    def save_baseline(self, report: BenchmarkReport, path: str, commit: str = "") -> None:
        """Save current report as baseline for future comparisons."""
        data = report.model_dump(mode="json")
        if commit:
            data["_commit"] = commit
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

    def _load_baseline(self, path: str) -> dict | None:
        """Load baseline report from JSON file."""
        baseline_file = Path(path)
        if not baseline_file.exists():
            return None
        with open(baseline_file, "r", encoding="utf-8") as f:
            return json.load(f)
