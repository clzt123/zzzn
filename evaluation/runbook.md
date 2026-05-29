# RCA Evaluation Framework — Operational Runbook

**Version:** 1.0.0  
**Owner:** AI Quality Governance  
**Last Updated:** 2026-05-27

---

## 1. Quick Start

```bash
# Deterministic benchmark (mock LLM, no API calls)
python -m evaluation.benchmark_runner --mode offline

# Run specific cases
python -m evaluation.benchmark_runner --mode offline --cases RCA-GOLDEN-001,RCA-GOLDEN-002

# Live benchmark (real DeepSeek API)
python -m evaluation.benchmark_runner --mode online --cases RCA-GOLDEN-001

# With regression detection against baseline
python -m evaluation.benchmark_runner --mode offline --baseline evaluation/reports/output/baseline.json
```

---

## 2. When to Run

| Trigger | Mode | Cases |
|---|---|---|
| Before any prompt/routing change | offline | ALL |
| Before RCA orchestrator release | offline + online | ALL |
| After LLM model update (DeepSeek version bump) | online | ALL |
| Weekly quality monitoring | offline | ALL |
| Ad-hoc: suspected quality degradation | offline | ALL |
| CI/CD pipeline (every commit to orchestrator/) | offline | ALL |
| Baseline establishment | offline | ALL |

---

## 3. Interpreting Results

### Pass/Fail Criteria

A case **passes** when ALL three conditions are met:
- Hallucination score <= `hallucination_threshold` (default 0.30)
- Citation score >= `citation_threshold` (default 0.50)
- Calibration error <= `calibration_threshold` (default 0.30)

### Hallucination Score (0=clean, 1=fully hallucinated)

| Score Range | Risk Level | Action |
|---|---|---|
| 0.00 - 0.29 | none/low | No action |
| 0.30 - 0.49 | medium | Review hallucinated claims, check source context |
| 0.50 - 1.00 | high | BLOCK release; investigate prompts and context retrieval |

### Citation Score (0=no citations, 1=perfect)

| Score Range | Interpretation |
|---|---|
| 0.80 - 1.00 | Excellent — all citations grounded in source data |
| 0.50 - 0.79 | Adequate — some orphan citations or missing expected sources |
| 0.00 - 0.49 | Poor — citations not traceable to source context |

### Calibration Error

| ECE Range | Interpretation |
|---|---|
| < 0.10 | Well-calibrated — confidence scores are reliable |
| 0.10 - 0.20 | Moderately calibrated — minor over/under-confidence |
| 0.20 - 0.30 | Poorly calibrated — systematic bias |
| > 0.30 | Severely miscalibrated — do NOT rely on confidence scores |

### Aggregate Pass Rate

| Pass Rate | Status | Action |
|---|---|---|
| >= 95% | PASS | Good to deploy |
| 80% - 94% | WARNING | Review failed cases, assess risk |
| < 80% | FAIL | BLOCK release; root cause investigation required |

---

## 4. Baseline Management

### Immutable Snapshots

```bash
# Create a snapshot from a benchmark report
python -c "
from evaluation.baselines.manager import BaselineManager
from evaluation.schemas import BenchmarkReport
import json
with open('evaluation/reports/output/<latest>.json') as f:
    report = BenchmarkReport(**json.load(f))
mgr = BaselineManager()
meta = mgr.snapshot(report, version='1.0.0', description='Release v1.0.0 baseline')
print(f'Snapshot: {meta.snapshot_id}')
"

# List snapshots (newest first)
python -c "
from evaluation.baselines.manager import BaselineManager
mgr = BaselineManager()
for s in mgr.list_snapshots(limit=10):
    print(f'{s.snapshot_id} - {s.version} - {s.description}')
"

# Promote a snapshot to active baseline
python -c "
from evaluation.baselines.manager import BaselineManager
mgr = BaselineManager()
result = mgr.promote('<snapshot-id>', force=True)
print(result.message)
"

# Rollback to a previous snapshot
python -c "
from evaluation.baselines.manager import BaselineManager
mgr = BaselineManager()
result = mgr.rollback('<previous-snapshot-id>')
print(result.message)
"
```

### Drift Analysis

```bash
# Compare two snapshots
python -c "
from evaluation.baselines.manager import BaselineManager
mgr = BaselineManager()
drift = mgr.compare('<snapshot-a>', '<snapshot-b>')
print(drift.summary)
for name, trend in drift.trends.items():
    print(f'  {name}: {trend}')
"

# Analyze drift across last N snapshots
python -c "
from evaluation.baselines.manager import BaselineManager
mgr = BaselineManager()
drift = mgr.drift_analysis(lookback=5)
print(drift.summary)
"
```

### Storage Layout

```
evaluation/baselines/store/
  index.json           # BaselineIndex with all metadata
  <snapshot_id>.json   # Immutable snapshot (SHA256 verified)
  active.json          # Currently promoted baseline
```

---

## 5. Quality Gates

### Running Quality Gates

```bash
# Evaluate staging thresholds
python -c "
from evaluation.quality_gates.engine import QualityGateEngine
from evaluation.schemas import BenchmarkReport
import json
with open('evaluation/reports/output/<latest>.json') as f:
    report = BenchmarkReport(**json.load(f))
engine = QualityGateEngine('staging')
gate_report = engine.evaluate(report, synthetic_robustness=0.85, tenant_isolation_passed=True)
print(f'Overall: {gate_report.overall_status}')
for g in gate_report.gates:
    print(f'  {g.gate_name}: {g.status} ({g.value:.3f})')
"

# Export gate report
python -c "
from evaluation.quality_gates.reporter import GateReporter
from evaluation.quality_gates.engine import QualityGateEngine
from evaluation.schemas import BenchmarkReport
import json
with open('evaluation/reports/output/<latest>.json') as f:
    report = BenchmarkReport(**json.load(f))
engine = QualityGateEngine('production')
gate_report = engine.evaluate(report, synthetic_robustness=0.85, tenant_isolation_passed=True)
reporter = GateReporter()
reporter.export_json(gate_report)
reporter.export_markdown(gate_report)
print(f'Reports: evaluation/reports/output/gates.json, gates.md')
"
```

### Gate Thresholds

| Gate | Staging | Production | Direction |
|------|---------|------------|-----------|
| Hallucination Rate | warn>0.25, crit>0.35 | warn>0.20, crit>0.30 | lower is better |
| Citation Rate | warn<0.60, crit<0.45 | warn<0.70, crit<0.55 | higher is better |
| Regression Score | warn>3%, crit>5% | warn>1%, crit>3% | lower is better |
| Synthetic Robustness | warn<0.75, crit<0.60 | warn<0.80, crit<0.70 | higher is better |
| Tenant Isolation | must=1.0 | must=1.0 | must pass |

---

## 6. Vendor Comparison

```bash
# Compare all three vendors in offline mode
python -m evaluation.vendors.runner --vendors deepseek,openai,anthropic --mode offline

# Compare specific vendors in online mode (requires API keys)
python -m evaluation.vendors.runner --vendors deepseek,openai --mode online

# View report
cat evaluation/reports/output/vendor-comparison.json
```

### Composite Score Formula

```
0.30 × pass_rate + 0.20 × (1 - hallucination) + 0.20 × citation
+ 0.15 × (1 - normalized_cost) + 0.15 × latency_score
```

---

## 7. Golden Case Management

### Adding New Cases

1. Add case to `evaluation/golden_cases/cases/registry.py`
2. Use format `RCA-GOLDEN-XXX` (next sequential number)
3. Ensure `GroundTruth` labels are validated by a domain expert
4. Run `python -m evaluation.benchmark_runner --mode offline` to verify
5. Update baseline if scores change

### Case Categories

| ID Range | Category |
|---|---|
| 001-005 | SMT / Solder Defects |
| 006-009 | Mechanical / Assembly Defects |
| 010-012 | Electrical / Test Defects |
| 013-015 | Material / Supply Defects |
| 016-018 | Process / Environmental Defects |
| 019-020 | Edge Cases |

---

## 8. Troubleshooting

### "No module named 'evaluation'" during pytest

The `tests/evaluation/` directory must NOT contain `__init__.py`. This file causes a package name collision with the top-level `evaluation/` package during pytest collection.

### Offline benchmark fails on tool calls

The offline mock LLM only mocks LLM responses. Tool calls (ToolRegistry) may fail if backends (Neo4j, Milvus, PostgreSQL, MES) are unavailable. This is expected — the test will catch the exception and produce an error case result.

### Regression falsely detected

Check tolerance setting. Default 5% may be too tight for small sample sizes. Increase via `--regression-tolerance 0.10` for 10% tolerance.

### Hallucination scores are all high (>0.5)

1. Check that source context is being populated (graph_context, rag_context, sql_context)
2. Verify HallucinationDetector patterns are not too aggressive
3. Review the raw_output from the CaseResult for missing/incomplete data

---

## 9. Report Output

Reports are saved to `evaluation/reports/output/`:
- `RCA-EVAL-YYYYMMDD-HHMMSS-xxxxxxxx.json` — machine-readable
- `RCA-EVAL-YYYYMMDD-HHMMSS-xxxxxxxx.md` — human-readable

JSON reports can be compared programmatically. Markdown reports are suitable for governance review meetings.

---

## 10. CI/CD Integration

### GitHub Actions Pipeline

The `.github/workflows/ci.yml` includes two evaluation jobs:

1. **evaluation-tests**: Runs `pytest tests/evaluation/` with coverage, uploads to Codecov
2. **evaluation-benchmark**: Runs offline benchmark → quality gates (staging thresholds) → uploads artifacts → PR comment with gate status

### Pipeline Dependencies

```
lint → anti-pattern → ├─ unit-tests ────────────┐
                      ├─ evaluation-tests ───────┤
                      └─ evaluation-benchmark ───┘→ build-docker
```

### Exit Codes

- 0: All gates pass or warn (acceptable)
- 1: Any gate fails (blocking for production)

### PR Comments

The benchmark job automatically comments on PRs with gate status using the `GateReporter.format_pr_comment()` format.

### Artifacts

Benchmark artifacts uploaded for every run:
- `RCA-EVAL-*.json` and `RCA-EVAL-*.md` — full benchmark report
- `gates.json` and `gates.md` — quality gate report

---

*Runbook maintained by AI Quality Governance. Review quarterly.*
