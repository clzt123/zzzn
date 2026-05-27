#!/usr/bin/env python3
"""OpenTelemetry Trace Validator — validates every trace contains required fields.

Run against a running system (or recorded traces) to verify trace completeness.

Required trace attributes (per Production Hardening spec):
  - trace_id
  - factory_id
  - user_id
  - orchestrator_name
  - tool_name
  - llm_model
  - latency_ms
  - retry_count

Usage:
  python production/validation/tracing-validation/trace_validator.py --jaeger-url http://localhost:16686
"""
import argparse
import json
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone

REQUIRED_ATTRIBUTES = [
    "factory_id",
    "user_id",
    "orchestrator_name",
    "tool_name",
    "llm_model",
    "latency_ms",
    "retry_count",
]

ALLOWED_ORCHESTRATORS = {"rca", "risk", "trace", "report", "copilot"}


@dataclass
class TraceValidationResult:
    """Result of validating a single trace."""

    trace_id: str
    passed: bool = True
    missing_attributes: list[str] = field(default_factory=list)
    invalid_orchestrator: str | None = None
    negative_latency: bool = False
    notes: list[str] = field(default_factory=list)


@dataclass
class ValidationReport:
    """Aggregate validation report."""

    total_traces: int = 0
    passed: int = 0
    failed: int = 0
    failures: list[TraceValidationResult] = field(default_factory=list)
    missing_attribute_counts: dict[str, int] = field(default_factory=dict)
    generated_at: str = ""

    def success_rate(self) -> float:
        if self.total_traces == 0:
            return 0.0
        return self.passed / self.total_traces * 100


def validate_trace(trace: dict) -> TraceValidationResult:
    """Validate a single trace span against required attributes."""
    trace_id = trace.get("traceID", "unknown")
    result = TraceValidationResult(trace_id=trace_id)

    spans = trace.get("spans", [])
    if not spans:
        result.passed = False
        result.notes.append("No spans found in trace")
        return result

    for span in spans:
        tags = {t["key"]: t["value"] for t in span.get("tags", [])}

        # Check required attributes
        for attr in REQUIRED_ATTRIBUTES:
            if attr not in tags:
                result.missing_attributes.append(attr)
                result.passed = False

        # Validate orchestrator name
        orch = tags.get("orchestrator_name", "")
        if orch and orch not in ALLOWED_ORCHESTRATORS:
            result.invalid_orchestrator = orch
            result.passed = False

        # Validate latency
        latency = tags.get("latency_ms")
        if latency is not None:
            try:
                if float(latency) < 0:
                    result.negative_latency = True
                    result.passed = False
            except (ValueError, TypeError):
                result.notes.append(f"Invalid latency_ms value: {latency}")

        # Check trace propagation
        operation = span.get("operationName", "")
        if "span.kind" not in tags:
            result.notes.append(f"Missing span.kind in {operation}")

    return result


def fetch_traces(jaeger_url: str, service: str, limit: int = 100) -> list[dict]:
    """Fetch recent traces from Jaeger API."""
    end_time = int(time.time() * 1_000_000)  # microseconds
    start_time = end_time - 3600 * 1_000_000  # last hour

    url = (
        f"{jaeger_url}/api/traces?"
        f"service={service}&limit={limit}&start={start_time}&end={end_time}"
    )
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as exc:
        print(f"Failed to fetch traces from Jaeger: {exc}")
        return []


def validate_static_traces(traces_json_path: str) -> list[dict]:
    """Load traces from a JSON file for offline validation."""
    with open(traces_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_report(results: list[TraceValidationResult]) -> ValidationReport:
    """Aggregate validation results into a report."""
    report = ValidationReport(
        total_traces=len(results),
        generated_at=datetime.now(timezone.utc).isoformat(),
    )

    for r in results:
        if r.passed:
            report.passed += 1
        else:
            report.failed += 1
            report.failures.append(r)
            for attr in r.missing_attributes:
                report.missing_attribute_counts[attr] = (
                    report.missing_attribute_counts.get(attr, 0) + 1
                )

    return report


def print_report(report: ValidationReport) -> None:
    """Print validation report to stdout."""
    print("\n" + "=" * 60)
    print("  OpenTelemetry Trace Validation Report")
    print("=" * 60)
    print(f"  Generated:    {report.generated_at}")
    print(f"  Total traces:  {report.total_traces}")
    print(f"  Passed:        {report.passed}")
    print(f"  Failed:        {report.failed}")
    print(f"  Success rate:  {report.success_rate():.1f}%")
    print()

    if report.missing_attribute_counts:
        print("  Missing Attributes:")
        for attr, count in sorted(
            report.missing_attribute_counts.items(), key=lambda x: -x[1]
        ):
            print(f"    {attr}: {count} traces missing")

    if report.failures:
        print(f"\n  Failure Details (showing first 10):")
        for f in report.failures[:10]:
            print(f"    [{f.trace_id}]: {f.missing_attributes}")

    # Compliance status
    print("\n  Compliance Status:")
    all_ok = report.failed == 0
    print(f"    {'PASS' if all_ok else 'FAIL'} — {'All traces compliant' if all_ok else f'{report.failed} traces non-compliant'}")


# ── Synthetic Trace Generation (for testing without real Jaeger) ──


def generate_synthetic_traces() -> list[dict]:
    """Generate synthetic traces for validation testing.

    Includes both compliant and non-compliant traces to exercise
    all validation paths.
    """
    return [
        # Compliant: RCA trace
        {
            "traceID": "synthetic-rca-001",
            "spans": [{
                "operationName": "rca.analyze",
                "tags": [
                    {"key": "factory_id", "value": "lonhua"},
                    {"key": "user_id", "value": "u1"},
                    {"key": "orchestrator_name", "value": "rca"},
                    {"key": "tool_name", "value": "query_executor"},
                    {"key": "llm_model", "value": "deepseek-reasoner"},
                    {"key": "latency_ms", "value": "12450"},
                    {"key": "retry_count", "value": "0"},
                    {"key": "span.kind", "value": "server"},
                ],
            }],
        },
        # Compliant: Copilot trace
        {
            "traceID": "synthetic-copilot-001",
            "spans": [{
                "operationName": "copilot.chat",
                "tags": [
                    {"key": "factory_id", "value": "lonhua"},
                    {"key": "user_id", "value": "u1"},
                    {"key": "orchestrator_name", "value": "copilot"},
                    {"key": "tool_name", "value": "sql_query"},
                    {"key": "llm_model", "value": "deepseek-chat"},
                    {"key": "latency_ms", "value": "3200"},
                    {"key": "retry_count", "value": "1"},
                    {"key": "span.kind", "value": "server"},
                ],
            }],
        },
        # NON-COMPLIANT: Missing factory_id and user_id
        {
            "traceID": "synthetic-bad-001",
            "spans": [{
                "operationName": "copilot.chat",
                "tags": [
                    {"key": "orchestrator_name", "value": "copilot"},
                    {"key": "tool_name", "value": "unknown"},
                    {"key": "llm_model", "value": "deepseek-chat"},
                    {"key": "latency_ms", "value": "500"},
                    {"key": "retry_count", "value": "0"},
                ],
            }],
        },
        # NON-COMPLIANT: Invalid orchestrator + negative latency
        {
            "traceID": "synthetic-bad-002",
            "spans": [{
                "operationName": "unknown.flow",
                "tags": [
                    {"key": "factory_id", "value": "lonhua"},
                    {"key": "user_id", "value": "u1"},
                    {"key": "orchestrator_name", "value": "INVALID_ORCH"},
                    {"key": "tool_name", "value": "bad_tool"},
                    {"key": "llm_model", "value": "unknown"},
                    {"key": "latency_ms", "value": "-100"},
                    {"key": "retry_count", "value": "0"},
                ],
            }],
        },
    ]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate OpenTelemetry traces for required attributes"
    )
    parser.add_argument(
        "--jaeger-url",
        default="http://localhost:16686",
        help="Jaeger query API URL",
    )
    parser.add_argument(
        "--service",
        default="quality-ai-copilot",
        help="Service name to query",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=100,
        help="Max traces to fetch",
    )
    parser.add_argument(
        "--traces-file",
        help="Load traces from JSON file (offline mode)",
    )
    parser.add_argument(
        "--synthetic",
        action="store_true",
        help="Run against synthetic traces (CI mode)",
    )
    parser.add_argument(
        "--output",
        help="Save report to JSON file",
    )
    args = parser.parse_args()

    # Fetch or load traces
    if args.synthetic:
        traces = generate_synthetic_traces()
    elif args.traces_file:
        traces = validate_static_traces(args.traces_file)
    else:
        traces = fetch_traces(args.jaeger_url, args.service, args.limit)

    if not traces:
        print("No traces found. Run with --synthetic to test with sample data.")
        sys.exit(1)

    # Validate
    results = [validate_trace(t) for t in traces]
    report = generate_report(results)
    print_report(report)

    # Save
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "total_traces": report.total_traces,
                    "passed": report.passed,
                    "failed": report.failed,
                    "success_rate_pct": round(report.success_rate(), 1),
                    "missing_attribute_counts": report.missing_attribute_counts,
                    "failures": [
                        {
                            "trace_id": f.trace_id,
                            "missing": f.missing_attributes,
                        }
                        for f in report.failures
                    ],
                    "generated_at": report.generated_at,
                },
                f,
                indent=2,
                ensure_ascii=False,
            )
        print(f"\nReport saved to {args.output}")

    sys.exit(0 if report.failed == 0 else 1)


if __name__ == "__main__":
    main()
