# Factory-Specific Alert Policy

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27 | Owner: Operations

## Design Principle

Each factory has unique quality tolerances, shift patterns, and regulatory constraints. Alert thresholds must be factory-configurable without code changes. This document defines the default policy and the per-factory override mechanism.

## 1. Alert Severity Levels

| Level | Name | Response SLA | Notification Channel | Auto-Escalation |
|---|---|---|---|---|
| P0 | Critical | 5 min acknowledge, 30 min resolve | Phone + WeChat Work + DingTalk | Escalate to Engineering Lead at 10 min |
| P1 | Warning | 15 min acknowledge, 2 hr resolve | WeChat Work + DingTalk | Escalate to Factory QA Lead at 1 hr |
| P2 | Info | Next business day | Slack #quality-ai-alerts | None |

## 2. Default Alert Rules

### 2.1 Platform Health (All Factories)

| Alert | Condition | Severity | For | Interval |
|---|---|---|---|---|
| API Error Rate High | `rate(http_requests_total{status=~"5.."}[5m]) / rate(http_requests_total[5m]) > 0.01` | P0 | 5m | Every 5m while firing |
| API p95 Latency High | `histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 2.0` | P1 | 5m | Every 10m |
| SSE TTFB High | `histogram_quantile(0.95, rate(sse_ttfb_seconds_bucket[5m])) > 3.0` | P1 | 5m | Every 10m |
| SSE Connection Saturation | `sse_connections_active / sse_connections_max > 0.80` | P1 | 3m | Every 5m |
| Worker Queue Depth | `celery_queue_length{queue="default"} > 50` | P1 | 5m | Every 10m |
| DB Connection Pool Exhausted | `pg_connections_active / pg_connections_max > 0.85` | P0 | 3m | Every 5m |
| Redis Memory High | `redis_memory_used_bytes / redis_memory_max_bytes > 0.85` | P1 | 5m | Every 10m |
| DeepSeek API Error Rate | `rate(mes_adapter_errors_total{adapter="deepseek"}[10m]) > 0.05` | P0 | 5m | Every 5m |

### 2.2 Quality-Specific (Per Factory Defaults)

| Alert | Condition | Severity | For |
|---|---|---|---|
| RCA Hallucination Rate High | `rate(rca_hallucination_flagged_total[1h]) / rate(rca_completed_total[1h]) > 0.05` | P1 | 15m |
| Guardrail Block Rate Spike | `rate(guardrail_block_total[30m]) > 10` | P1 | 10m |
| MES Adapter Circuit Open | `mes_circuit_breaker_state{state="open"} == 1` | P0 | 1m |
| Tenant Isolation Violation | `tenant_isolation_violation_total > 0` | P0 | instant |
| RCA Generation Timeout Rate | `rate(rca_timeout_total[30m]) / rate(rca_completed_total[30m]) > 0.10` | P1 | 10m |

### 2.3 Cost Alerts

| Alert | Condition | Severity | For |
|---|---|---|---|
| Daily Token Cost Exceeded | `sum(increase(token_cost_usd_total[1d])) > 600` | P1 | 1h |
| Single Factory Cost Spike | `sum(increase(token_cost_usd_total{factory_id!=""}[1h])) by (factory_id) > 50` | P2 | 1h |

## 3. Per-Factory Threshold Overrides

Factory-specific thresholds stored in `configs/alerts/factory-{factory_id}.yml`:

```yaml
# configs/alerts/factory-foxconn-shenzhen.yml
factory_id: "foxconn-shenzhen"
overrides:
  alerts:
    rca_hallucination_rate:
      threshold: 0.03  # Stricter than default 0.05 (medical-grade components)
    rca_timeout_rate:
      threshold: 0.15  # Looser — complex PCB assemblies take longer
    daily_token_cost:
      threshold: 200    # Higher budget allocation
  suppression:
    windows:
      - start: "12:00"
        end: "13:00"
        alerts: ["rca_timeout_rate"]  # Lunch break — expected low activity
    maintenance:
      - date: "2026-06-15"
        start: "02:00"
        end: "06:00"
        reason: "Scheduled MES API upgrade"
        alerts: ["mes_circuit_open"]
  notification:
    p0_channel_override: "wechat_group_foxconn_sz_p0"
    additional_contacts:
      - name: "Foxconn QA Director"
        phone: "+86-xxx-xxxx-xxxx"
        email: "qa-director-sz@foxconn.com"
```

## 4. Factory Alert Profile Templates

### 4.1 High-Precision Factory (e.g., Medical, Aerospace)

| Parameter | Default | Strict |
|---|---|---|
| RCA hallucination rate | 5% | 2% |
| Guardrail block rate spike | 10/30min | 5/30min |
| RCA timeout rate | 10% | 5% |
| Extra alerts enabled | — | defect_code_anomaly, spc_violation |

### 4.2 High-Volume Factory (e.g., Consumer Electronics Assembly)

| Parameter | Default | Relaxed |
|---|---|---|
| RCA timeout rate | 10% | 20% |
| Worker queue depth | 50 | 100 |
| Daily token cost limit | $600 | $900 |
| Extra alerts enabled | — | None (reduce noise) |

### 4.3 Newly Onboarded Factory (First 30 Days)

| Parameter | Value |
|---|---|
| All P2 alerts suppressed | Reduce noise during learning period |
| RCA hallucination rate | Monitor-only (no alert) for first 2 weeks |
| Daily summary report | Sent to factory QA lead instead of real-time alerts |
| After 30 days | Switch to standard profile |

## 5. Alert Routing Matrix

| Factory | P0 Channel | P1 Channel | P2 Channel | Escalation |
|---|---|---|---|---|
| Foxconn Shenzhen | WeChat `#quality-p0-sz` | WeChat `#quality-p1-sz` | Slack `#quality-alerts-sz` | QA Director SZ |
| Foxconn Zhengzhou | WeChat `#quality-p0-zz` | WeChat `#quality-p1-zz` | Slack `#quality-alerts-zz` | QA Director ZZ |
| Foxconn Chengdu | WeChat `#quality-p0-cd` | WeChat `#quality-p1-cd` | Slack `#quality-alerts-cd` | QA Director CD |
| (new factory) | WeChat `#quality-p0-{id}` | WeChat `#quality-p1-{id}` | Slack `#quality-alerts-{id}` | Factory QA Lead |

## 6. Alert Silence Rules

| Rule | Condition | Max Silence |
|---|---|---|
| Planned Maintenance | `maintenance_window_active == 1` | Duration of window |
| Factory Holiday | `factory_holiday_active{factory_id="..."} == 1` | 24h |
| Known Issue (Has Postmortem) | Alert linked to open corrective action | 7 days |
| New Factory Ramp-Up | Factory age < 14 days | 14 days |

## 7. Alert Configuration Lifecycle

```
1. Propose: PR to configs/alerts/factory-{id}.yml
2. Review: Operations Lead + Factory QA Lead
3. Deploy: Merge to main → CI applies to Prometheus rules
4. Validate: Trigger test alert → verify routing
5. Review: Quarterly review of alert signal-to-noise ratio
```

## 8. Quarterly Alert Health Review

| Metric | Target | Action if Violated |
|---|---|---|
| Signal-to-Noise Ratio | >80% of P0 alerts are actionable | Review thresholds |
| Mean Time to Acknowledge (P0) | <3 min | Review oncall rotation |
| Mean Time to Resolve (P0) | <25 min | Review escalation path |
| False Positive Rate (P1) | <10% | Tune alert thresholds |
| Alert Fatigue Incidents | 0 | Interview oncall engineers |
