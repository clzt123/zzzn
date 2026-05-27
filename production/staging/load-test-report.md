# Staging Load Test Report

> Date: 2026-05-27 | Tool: k6 | Target: Staging Environment | Status: PENDING_EXECUTION

## Configuration

| Parameter | Staging Value | Production SLO |
|---|---|---|
| Peak VUs | 50 | 500 (planned) |
| Test Duration | 480s (8 min staged) | 300s + soak |
| Ramp Profile | 10→30→50→20→0 | 50→200→500→100→0 |
| Thresholds | Relaxed (staging hardware) | Full production SLOs |
| Test Factory | `lonhua` | All factories |

## Test Scenarios

| # | Scenario | % Traffic | Staging Threshold | Production SLO |
|---|---|---|---|---|
| 1 | Health Check | 20% | 100% 200 OK | 100% 200 OK |
| 2 | SSE Copilot Stream | 20% | p95 TTFB < 4000ms | p95 TTFB < 3000ms |
| 3 | RCA Analysis (sync) | 20% | p95 < 40000ms | p95 < 30000ms |
| 4 | RAG Retrieval | 20% | p95 < 800ms | p95 < 500ms |
| 5 | Tool Execution | 20% | p50 < 3000ms | p50 < 2000ms |

## Execution

```bash
k6 run production/staging/load-test/k6-staging-config.js \
  -e STAGING_BASE_URL=https://staging.quality-ai.example.com \
  -e TEST_USER=staging_test_user \
  -e TEST_PASS=staging_test_pass \
  -e TEST_FACTORY=lonhua \
  --out json=production/staging/load-test/results.json
```

## Expected Results

- [ ] All scenarios return non-error responses for >90% of requests
- [ ] SSE TTFB p95 < 4000ms on staging hardware
- [ ] RCA Analysis p95 < 40000ms with real DeepSeek API
- [ ] RAG Retrieval p95 < 800ms on staging Milvus/Neo4j
- [ ] No SSE connection leaks (connection count returns to baseline post-test)
- [ ] DeepSeek API rate limit not hit during test ramp

## Production Comparison

The staging results will be compared against the synthetic benchmark projections:

| Workflow | Synthetic p95 | Staging p95 | Delta |
|---|---|---|---|
| SSE TTFB | 2,211ms | — | — |
| SSE Total | 6,819ms | — | — |
| RCA Analysis | 12,826ms | — | — |
| RAG Retrieval | 197ms | — | — |
| Tool Execution | 774ms | — | — |

## Go/No-Go for Production Load Testing

- [ ] Staging results within 2x of synthetic projections
- [ ] No cascading failures under load
- [ ] Health check passes throughout test
- [ ] k6 thresholds not breached
