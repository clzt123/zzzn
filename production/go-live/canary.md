# Canary Rollout Plan

> Quality AI Copilot v1.0.0 — Staged Traffic Promotion

## Promotion Gates

### Stage 1: 10% Traffic (T+0 → T+15min)

**Traffic split**: 10% new version / 90% stable (or maintenance page)

**Success criteria**:
- [ ] Error rate < 0.5%
- [ ] p95 API latency < 2500ms (baseline + 25%)
- [ ] SSE TTFB p95 < 3500ms
- [ ] Zero tenant isolation violations
- [ ] Zero MES circuit breaker opens
- [ ] All health checks green

**Decision at T+15**: PROMOTE to 50% / ROLLBACK

### Stage 2: 50% Traffic (T+15 → T+30min)

**Traffic split**: 50% new / 50% stable

**Additional criteria**:
- [ ] Error rate < 0.3% (lower due to higher volume)
- [ ] p95 API latency stable (not trending up)
- [ ] SSE concurrent connections < 250 (50% of capacity)
- [ ] DeepSeek API rate limit not hit
- [ ] No log anomalies (Loki query for ERROR lines)

**Decision at T+30**: PROMOTE to 100% / ROLLBACK

### Stage 3: 100% Traffic (T+30 → T+60min)

**Traffic split**: 100% new version

**Full criteria**:
- [ ] Error rate < 0.1% (production SLO)
- [ ] p95 API latency < 2000ms (production SLO)
- [ ] SSE TTFB p95 < 3000ms (production SLO)
- [ ] RCA p95 < 30000ms (production SLO)
- [ ] All Grafana dashboards green
- [ ] DeepSeek API cost within budget (<$5/hr)

**Decision at T+60**: GO-LIVE COMPLETE / ROLLBACK

## Monitoring During Canary

| Metric | Dashboard | Alert |
|---|---|---|
| API Error Rate | API Latency Dashboard | >0.1% → page oncall |
| API p95 Latency | API Latency Dashboard | >2000ms → warn |
| SSE TTFB | SSE Connections Dashboard | >3000ms → warn |
| SSE Connections | SSE Connections Dashboard | >450 → page oncall |
| MES Circuit Status | Custom | OPEN → page oncall |
| LLM Cost | Custom | >$10/hr → warn |

## Rollback Decision

If ANY gate fails at any stage, initiate [rollback.md](rollback.md) IMMEDIATELY. Do not attempt to fix in place.

## Canary Log

| Stage | Start | End | Decision | Signed |
|---|---|---|---|---|
| 10% | — | — | — | — |
| 50% | — | — | — | — |
| 100% | — | — | — | — |
