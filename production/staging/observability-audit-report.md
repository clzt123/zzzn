# Observability Audit Report

> Date: 2026-05-27 | Environment: Staging | Status: PENDING_DEPLOYMENT

## Audit Checklist

### Tracing (Jaeger + OpenTelemetry)

| Check | Status |
|---|---|
| 7 required attributes per span (trace_id, factory_id, user_id, orchestrator_name, tool_name, llm_model, latency_ms, retry_count) | PASS (code) |
| Jaeger collector reachable at otel-collector:4317 | PENDING (deploy) |
| Trace sample rate configured (0.1 in staging) | PENDING (deploy) |
| Trace propagates through API → Orchestrator → Tool → Repository | PENDING (deploy) |
| factory_id present in every span | PASS (code) |

### Metrics (Prometheus + Grafana)

| Check | Status |
|---|---|
| Prometheus scraping /metrics endpoint | PENDING (deploy) |
| Custom k6 trend metrics (TTFB, inter-token, stream duration, reconnect) | READY (script) |
| API Latency Dashboard (requests/sec, p95, error rate, uptime) | READY (dashboards created) |
| SSE Connections Dashboard (active, TTFB, stream duration, reconnect) | READY (dashboards created) |
| Alert rules defined for SLO breaches | PENDING (wiring) |

### Logging (structlog + Loki)

| Check | Status |
|---|---|
| structlog with trace_id propagation | PASS (code) |
| factory_id in every log context | PASS (code) |
| JSON log format for Loki ingestion | PASS (code) |
| Loki datasource configured in Grafana | READY (config created) |
| Log retention: 7 days (staging) | PENDING (deploy) |

### Alerting (Prometheus AlertManager)

| SLO Alert | Threshold | Status |
|---|---|---|
| API Error Rate > 0.1% | rate(5xx) / rate(all) > 0.001 | PENDING (wiring) |
| API p95 Latency > 2000ms | histogram_quantile(0.95, ...) > 2000 | PENDING (wiring) |
| SSE TTFB > 3000ms | histogram_quantile(0.95, ...) > 3000 | PENDING (wiring) |
| SSE Connections > 450 | sse_connections_active > 450 | PENDING (wiring) |
| DeepSeek API Cost > $10/hr | rate(cost_total[1h]) > 10 | PENDING (wiring) |

### Runbooks

| Runbook | Status |
|---|---|
| API Outage Response | READY |
| LLM Timeout / DeepSeek Unavailable | READY |
| Redis Failure / Cache Degradation | READY |
| Kafka Backpressure (if applicable) | READY |
| SSE Stall / Connection Leak | READY |

## Go/No-Go

- [ ] All Grafana dashboards render with live data
- [ ] Traces visible in Jaeger UI with full attribute set
- [ ] Logs searchable in Loki via Grafana Explore
- [ ] At least 3 SLO alerts configured and firing on test breach
- [ ] All 5 runbooks verified against staging incidents
