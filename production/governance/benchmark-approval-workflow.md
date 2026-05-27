# Benchmark Approval Workflow

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27

## Overview

This document defines the gate-based approval workflow for promoting AI changes from staging to production using the RCA Evaluation Framework.

## Workflow

```
PR Opened
  → CI: Evaluation Benchmark (offline, all 20 golden cases)
  → CI: Quality Gates (staging thresholds)
  → PR Comment: Gate Status
  → Code Review + Gate Review
  → Merge to develop
  → Staging Deploy
  → Online Benchmark (real LLM)
  → Quality Gates (production thresholds)
  → Go/No-Go
  → Production Deploy
```

## Stage 1: PR Quality Gates (Automated)

Runs on every PR as part of CI (`evaluation-benchmark` job).

**Pass**: All 5 gates pass or warn. PR may proceed.
**Warn**: One or more gates warn. Review required but can proceed with justification.
**Fail**: One or more gates fail. PR is blocked until:
- Root cause is identified and fixed, OR
- AI Quality Lead approves override with documented justification

### Override Process
1. Create issue in `QUALITY` project with tag `gate-override`
2. Document: which gate, why it failed, why it's safe to proceed
3. AI Quality Lead approval
4. Override recorded in baseline snapshot description

## Stage 2: Staging Online Benchmark

Before staging deploy, run online benchmark with real LLM API calls:
```bash
python -m evaluation.benchmark_runner --mode online
python -m evaluation.quality_gates.engine --report <latest> --environment staging
```

## Stage 3: Production Gating

Before production deploy:
```bash
# 1. Online benchmark against production baseline
python -m evaluation.benchmark_runner --mode online --baseline evaluation/baselines/store/active.json

# 2. Production threshold evaluation
python -m evaluation.quality_gates.engine --report <latest> --environment production

# 3. Vendor comparison (if model changed)
python -m evaluation.vendors.runner --vendors deepseek,openai,anthropic --mode online
```

**Auto-block conditions**:
- Any production gate in "fail" status
- Regression delta > 5%
- Tenant isolation verification failure
- Isolation verification failure

## Baseline Promotion

After successful production deploy:
```bash
python -m evaluation.baselines.manager snapshot \
  --report evaluation/reports/output/RCA-EVAL-<id>.json \
  --version <new-version> \
  --description "Production baseline post-<change-description>"

python -m evaluation.baselines.manager promote --id <snapshot-id>
```

## Emergency Rollback

If production degradation is detected:
1. Rollback deploy to previous version
2. Rollback baseline: `python -m evaluation.baselines.manager rollback --id <previous-snapshot-id>`
3. Create incident per [benchmark-incident-response.md](benchmark-incident-response.md)
4. Post-mortem within 24 hours
