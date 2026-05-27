# Model Promotion Checklist

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27

## When to Use This Checklist

Use this checklist when:
- Upgrading the LLM model version (e.g., deepseek-chat v2 → v3)
- Switching LLM vendors (e.g., DeepSeek → OpenAI)
- Changing model temperature, max_tokens, or other inference parameters
- Updating prompt templates used in RCA orchestration
- Adding or removing tools available to the RCA orchestrator

## Pre-Promotion Checklist

### 1. Baseline Snapshot
- [ ] Create baseline snapshot of current production performance
  ```bash
  python -m evaluation.benchmark_runner --mode online
  python -m evaluation.baselines.manager snapshot \
    --report evaluation/reports/output/<latest>.json \
    --version <current-version> \
    --description "Pre-promotion baseline for <change-description>"
  ```

### 2. Offline Benchmark
- [ ] Run offline benchmark against all 20 golden cases
- [ ] Verify all cases complete without errors
- [ ] Check that pass rate >= current baseline pass rate

### 3. Online Benchmark
- [ ] Run online benchmark with candidate model
- [ ] Compare hallucination score: must not increase by > 10%
- [ ] Compare citation score: must not decrease by > 10%
- [ ] Compare calibration ECE: must stay < 0.2

### 4. Quality Gates (Staging)
- [ ] Run quality gates with staging thresholds
- [ ] All gates pass or warn (no failures)
- [ ] Document any warnings with justification

### 5. Vendor Comparison (if switching vendors)
- [ ] Run vendor comparison: `python -m evaluation.vendors.runner --vendors <old>,<new> --mode online`
- [ ] Review composite scores, latency, and cost
- [ ] Confirm cost/performance tradeoff is acceptable

### 6. Synthetic Robustness
- [ ] Generate synthetic cases: `python -m evaluation.synthetic_cases.generator --source-ids all --count 20`
- [ ] Run benchmark against synthetic cases
- [ ] Synthetic robustness score >= 0.75 (staging) or >= 0.80 (production)

### 7. Regression Check
- [ ] Compare against active baseline
- [ ] No regressions exceeding production thresholds
- [ ] If regression detected: document and get AI Quality Lead approval

### 8. Isolation Verification
- [ ] Run: `grep -r "from evaluation" apps/ orchestrators/ services/ tools/ common/ api/ worker/ || echo "CLEAN"`
- [ ] Anti-pattern scan returns 0 violations

## Promotion Decision

| Criterion | Go | No-Go |
|-----------|-----|-------|
| Quality Gates | All pass or warn | Any fail |
| Regression Delta | <= 3% | > 3% production |
| Pass Rate | >= current baseline | < current baseline - 5% |
| Hallucination | <= current + 0.05 | > current + 0.10 |

## Post-Promotion

- [ ] Promote snapshot to active: `python -m evaluation.baselines.manager promote --id <snapshot-id>`
- [ ] Tag release with baseline snapshot ID
- [ ] Update runbook with new model version
- [ ] Notify AI Quality channel
- [ ] Schedule 1-week follow-up drift check
