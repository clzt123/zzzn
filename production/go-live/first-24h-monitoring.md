# First 24 Hours Monitoring Checklist

> Quality AI Copilot v1.0.0 — Post-Go-Live

## Hour 1 (Go-Live Complete)

- [ ] Confirm all services healthy (`docker-compose ps`)
- [ ] Verify Grafana dashboards rendering live data
- [ ] Check Jaeger for complete trace spans (all 7 attributes)
- [ ] Verify Loki receiving logs (query: `{job="api"}`)
- [ ] Confirm DeepSeek API responding (RCA workflow test)
- [ ] Check MES adapter health (no circuit breaker open)
- [ ] Verify SSE streaming (manual test)

## Hour 2

- [ ] Review error rate for any patterns
- [ ] Check p95 latency trends (increasing = warning)
- [ ] Verify SSE connection count stable
- [ ] Check Redis cache hit rate
- [ ] Review database connection pool utilization
- [ ] Verify no cross-factory data in logs (spot check)

## Hour 4

- [ ] Run smoke test suite (`python production/go-live/smoke-tests.py`)
- [ ] Review LLM token costs — compare against benchmark projection ($3.50/hr)
- [ ] Check disk usage on all volumes
- [ ] Verify backup job ran successfully (if scheduled)
- [ ] Review Prometheus alert manager for any triggered alerts

## Hour 8

- [ ] Full test suite run (`pytest tests/ --tb=no -q`)
- [ ] Review all Jaeger traces for latency outliers
- [ ] Check Milvus collection size and partition balance
- [ ] Review Neo4j query performance (slow query log)
- [ ] Verify SSL certificate expiry (>30 days)

## Hour 12

- [ ] Compare actual vs projected token costs (cumulative)
- [ ] Review all ERROR-level logs in Loki
- [ ] Check for memory leaks (container memory trending up)
- [ ] Verify SSE reconnect rate within normal bounds
- [ ] Run tenant isolation spot check

## Hour 24

- [ ] Full observability review:
  - [ ] API: requests, latency, errors (24h view)
  - [ ] SSE: connections, TTFB, duration (24h view)
  - [ ] LLM: calls, tokens, cost (24h cumulative)
  - [ ] MES: health, latency, errors (24h view)
- [ ] Compare 24h costs against benchmark ($84/day projected)
- [ ] Run production smoke tests
- [ ] Write shift handoff notes for next oncall

## Incident Log

| Time | Severity | Description | Resolution | Duration |
|---|---|---|---|---|
| — | — | — | — | — |

## Sign-Off

| Checkpoint | Time | Status | Signed |
|---|---|---|---|
| Hour 1 | — | — | — |
| Hour 2 | — | — | — |
| Hour 4 | — | — | — |
| Hour 8 | — | — | — |
| Hour 12 | — | — | — |
| Hour 24 | — | — | — |
