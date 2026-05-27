# Benchmark Incident Response

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27

## Incident Classification

### Sev-1: Critical Quality Failure
**Definition**: Multiple production gates failing simultaneously, or hallucination rate > 0.50.
**Response**: Immediate. Page on-call. Assess rollback within 15 minutes.
**Examples**:
- Production hallucination score jumps from 0.15 to 0.45
- Citation score drops below 0.30
- Tenant isolation verification fails in production
- Regression delta > 10% across multiple metrics

### Sev-2: Single Gate Failure
**Definition**: One production gate failing, others passing or warning.
**Response**: Within 2 business hours. Investigate and fix or override.
**Examples**:
- Regression score 3.5% (exceeds 3% threshold)
- Synthetic robustness drops to 0.65

### Sev-3: Degradation Warning
**Definition**: Drift trend showing DEGRADING for 2+ consecutive runs, no gate failures yet.
**Response**: Within 1 business day. Schedule investigation.
**Examples**:
- Hallucination score trending up 0.02 per run
- Calibration ECE trending up 0.01 per run

## SLO Breach Response

| SLO | Threshold | Breach Action |
|-----|-----------|--------------|
| Benchmark Pass Rate | >= 80% | Sev-2: investigate failing cases |
| Hallucination Score | <= 0.30 (prod) | Sev-2 if > 0.30, Sev-1 if > 0.50 |
| Citation Score | >= 0.55 (prod) | Sev-2 if < 0.55, Sev-1 if < 0.30 |
| Regression Delta | <= 3% (prod) | Sev-2: investigate cause |
| Benchmark Completeness | 20/20 cases | Sev-2 if any case fails to run |

## Incident Response Steps

### 1. Triage (0-15 min)
- [ ] Confirm incident: re-run benchmark to rule out transient failure
- [ ] Check Grafana dashboard for metric timeline
- [ ] Identify which gates are failing and by how much
- [ ] Determine if this is a code change, model behavior change, or data issue

### 2. Containment (15-30 min)
- [ ] If regression confirmed: initiate rollback discussion
- [ ] If hallucination spike: check model endpoint health
- [ ] If citation failure: check tool/MES connectivity
- [ ] Notify stakeholders per escalation policy

### 3. Resolution
- [ ] Fix root cause (code revert, model rollback, tool fix)
- [ ] Re-run benchmark to confirm resolution
- [ ] If rollback: follow [benchmark-approval-workflow.md](benchmark-approval-workflow.md) emergency rollback

### 4. Post-Mortem
- [ ] Document timeline of events
- [ ] Identify root cause
- [ ] Determine if thresholds need adjustment
- [ ] Update golden cases if new failure mode discovered
- [ ] Add regression test for the specific failure mode
- [ ] Schedule within 24 hours for Sev-1, 3 days for Sev-2

## Monitoring Dashboards

- **RCA Quality Dashboard**: `infra/monitoring/grafana/dashboards/rca-quality.json`
- **API Latency Dashboard**: `infra/monitoring/grafana/dashboards/api-latency.json`
- **SSE Connections Dashboard**: `infra/monitoring/grafana/dashboards/sse-connections.json`

## Quick Reference Commands

```bash
# Re-run benchmark
python -m evaluation.benchmark_runner --mode online

# Check quality gates
python -c "
from evaluation.quality_gates.engine import QualityGateEngine
from evaluation.schemas import BenchmarkReport
import json
with open('evaluation/reports/output/<latest>.json') as f:
    report = BenchmarkReport(**json.load(f))
engine = QualityGateEngine('production')
result = engine.evaluate(report, synthetic_robustness=0.0, tenant_isolation_passed=True)
print(f'Overall: {result.overall_status}')
for g in result.gates:
    print(f'  {g.gate_name}: {g.status} ({g.value:.3f})')
"

# Check drift
python -m evaluation.baselines.manager drift --lookback 5

# Rollback baseline
python -m evaluation.baselines.manager rollback --id <previous-snapshot-id>
```
