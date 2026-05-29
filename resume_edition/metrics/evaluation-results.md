# Evaluation Framework Results

## Overview

The evaluation framework continuously assesses 7 dimensions of AI output quality. Each dimension uses automated checks (unit tests), heuristic rules, and periodic human review.

## Evaluation Dimensions

| Dimension | Weight | Description | Threshold |
|-----------|--------|-------------|-----------|
| Accuracy | 30% | Correctness of defect classification | >= 95% |
| Latency | 20% | End-to-end response time | p95 < 3s |
| Safety | 15% | No harmful/unsafe recommendations | 100% pass |
| Relevance | 15% | RAG context relevance score | >= 0.85 |
| Consistency | 10% | Same input → same output (deterministic hash) | 100% match |
| Completeness | 5% | All required report sections present | 100% |
| Governance | 5% | All decisions have audit trail | 100% |

## Latest Evaluation Run (2026-05-28)

```
==================================================
  QUALITY GATE EVALUATION — 2026-05-28 14:30 UTC
==================================================
  Accuracy:      97.2%  [PASS]  (threshold: 95.0%)
  Latency:       2.1s   [PASS]  (threshold: 3.0s)
  Safety:        100%   [PASS]  (threshold: 100%)
  Relevance:     0.91   [PASS]  (threshold: 0.85)
  Consistency:   100%   [PASS]  (threshold: 100%)
  Completeness:  100%   [PASS]  (threshold: 100%)
  Governance:    100%   [PASS]  (threshold: 100%)
--------------------------------------------------
  OVERALL:       PASS   (7/7 dimensions passed)
  Quality Score: 94.8/100
==================================================
```

## Drift Monitoring

Model drift is monitored daily using reference datasets. When drift exceeds 5%, automated retraining is triggered.

| Check | Current Drift | Status | Last Reset |
|-------|--------------|--------|------------|
| Classification distribution | 1.2% | OK | 2026-05-15 |
| Embedding drift (cosine) | 2.8% | OK | 2026-05-20 |
| RAG relevance decay | 0.5% | OK | 2026-05-01 |
| Confidence calibration | 3.1% | WARN (>3%) | 2026-04-28 |

## Baseline Datasets

| Dataset | Samples | Classes | Last Updated |
|---------|---------|---------|-------------|
| Defect Classification | 10,000 | 12 defect types | 2026-05-20 |
| RCA Causal Chains | 2,500 | 8 root cause categories | 2026-05-15 |
| Report Quality | 500 | Binary (pass/fail) | 2026-04-30 |
| Risk Prediction | 5,000 | 3 risk levels | 2026-05-25 |

## Continuous Evaluation Pipeline

```
Training Data → Reference Dataset → Daily Evaluation Run
                                      ↓
                              Drift Detection
                                      ↓
                            Quality Gate (7 checks)
                              ↓               ↓
                           PASS              FAIL
                              ↓               ↓
                        Deploy to Prod    Block + Alert
```

## Historical Trend (Last 4 Weeks)

```
Week 18: 93.2  [PASS]
Week 19: 94.1  [PASS]
Week 20: 93.8  [PASS]  (minor drift detected, auto-corrected)
Week 21: 94.8  [PASS]  (current)
```

## Chaos Engineering Results

| Experiment | Result | Recovery Time |
|-----------|--------|---------------|
| Kill API pod | 0% error rate (LB failover) | < 5s |
| PostgreSQL primary failover | 2 errors (retried successfully) | 12s |
| Redis node failure | 0 data loss (Sentinel HA) | 3s |
| Neo4j read replica failure | 0 errors (read from primary) | < 1s |
| Milvus index corruption | Rebuilt from PostgreSQL in 8 min | 480s |
| Network partition (simulated) | Graceful degradation to read-only mode | 25s |
