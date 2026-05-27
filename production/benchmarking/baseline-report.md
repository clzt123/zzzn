# Production Baseline Benchmark Report

> Generated: 2026-05-27 | Environment: Synthetic | Iterations: 100 per workflow

## SLO Compliance Summary

| Workflow | p50 (ms) | p95 (ms) | SLO Threshold (ms) | Status |
|---|---|---|---|---|
| RCA Analysis (DeepSeek-R1) | 10,098 | 12,826 | p95 < 30,000 | PASS |
| Copilot Chat SSE TTFB | 1,525 | 2,211 | p95 < 3,000 | PASS |
| Copilot Chat SSE Total | 5,043 | 6,819 | p95 < 30,000 | PASS |
| RAG Retrieval (Milvus+Neo4j) | 152 | 197 | p95 < 500 | PASS |
| Tool Execution (SQL+MES) | 534 | 774 | p50 < 2,000 | PASS |
| Report 8D | 15,848 | 19,498 | p95 < 60,000 | PASS |
| Report Daily Brief | 6,592 | 7,877 | — | PASS |

## Token Cost Estimates (per 1,000 calls, USD)

| Workflow | Model | Input Tokens | Output Tokens | Cost/1k Calls |
|---|---|---|---|---|
| RCA Analysis | deepseek-reasoner | 1,200 | 800 | $2.41 |
| Copilot Chat | deepseek-chat | 600 | 300 | $0.17 |
| RAG Retrieval | bge-m3 (local) | 150 | 0 | $0.00 |
| Tool Execution | deepseek-chat | 200 | 500 | $0.17 |
| Report 8D | deepseek-reasoner | 800 | 2,000 | $4.82 |
| Report Daily | deepseek-chat | 400 | 800 | $0.28 |

**Estimated Hourly Cost (mixed workload): ~$3.50 USD**

## Concurrency Capacity

| Metric | Capacity |
|---|---|
| SSE Concurrent Clients | 500 |
| Sync API RPS per Instance | 50-100 |
| RCA Concurrent Limit | ~20 (DeepSeek API constrained) |
| RAG QPS per Milvus Node | ~200 |

## Recommendations

1. RCA workflow cost dominated by deepseek-reasoner ($2.41/1k calls) — cache frequent RCA results
2. SSE TTFB p95 at 2,211ms has 789ms headroom before SLO breach — monitor in real environment
3. Tool execution p50 at 534ms is well within 2,000ms SLO — processing budget for real MES latency
4. Report 8D is the most expensive workflow ($4.82/1k) — consider batching or scheduled generation
