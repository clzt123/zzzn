# GA Go-Live Checklist

> Quality AI Copilot v1.0.0-RC1 → GA | Target Date: — | Status: NOT_STARTED

## Pre-Go-Live (T-7 days)

### Infrastructure
- [ ] Production environment provisioned (hardware per capacity model)
- [ ] SSL certificates provisioned for production domain
- [ ] DNS configured (api.quality-ai.example.com, app.quality-ai.example.com)
- [ ] DeepSeek API production key provisioned (higher rate limits)
- [ ] Foxconn MES production endpoint whitelisted
- [ ] All secrets populated in production `.env` (NOT in repo)
- [ ] Database backups scheduled and verified
- [ ] Monitoring stack (Prometheus, Grafana, Loki, Jaeger) running
- [ ] PagerDuty/oncall integration tested

### Security
- [ ] Dependency CVE scan clean (0 critical/high CVEs)
- [ ] Container image scan clean
- [ ] Secrets exposure scan clean
- [ ] Red team test: 36/36 attacks blocked
- [ ] Tenant isolation: 0 leaks across 5 layers
- [ ] HTTPS enforced on all endpoints

### Testing
- [ ] Full test suite: 620+ passed, 0 failed
- [ ] Staging load test: all thresholds met
- [ ] Real MES connectivity verified
- [ ] Staging smoke tests: 8/8 passed
- [ ] Anti-pattern scan: 0 violations across 144 files

### Operations
- [ ] 5 operational runbooks reviewed and accessible
- [ ] Rollback procedure dry-run completed
- [ ] Oncall schedule confirmed for first week
- [ ] Incident classification matrix published
- [ ] Architecture baseline published

### Release
- [ ] RELEASE_NOTES_RC1.md published
- [ ] RELEASE_MANIFEST.json published
- [ ] SBOM.json published
- [ ] ARCHITECTURE_BASELINE.md published
- [ ] Git tag `v1.0.0-RC1` created
- [ ] All Docker images built and tagged

## Go/No-Go Decision (T-24 hours)

Per [RC1_FINAL_GO_NO_GO.md](../go-live/RC1_FINAL_GO_NO_GO.md):

- [ ] Architecture Lead: GO / NO_GO
- [ ] Security Lead: GO / NO_GO
- [ ] QA Lead: GO / NO_GO
- [ ] DevOps Lead: GO / NO_GO
- [ ] Product Owner: GO / NO_GO

**Decision**: GO / CONDITIONAL_GO / NO_GO (circle one)

## Go-Live Day (T+0)

### Phase 1: Infrastructure (T-60min)
- [ ] Databases started and healthy
- [ ] Migrations applied
- [ ] Backup verified

### Phase 2: Services (T-45min)
- [ ] API, Worker, Embedding started
- [ ] Health check: `curl https://api.quality-ai.example.com/health` → OK
- [ ] Frontend + Nginx started

### Phase 3: Monitoring (T-30min)
- [ ] Grafana dashboards rendering live data
- [ ] Jaeger receiving traces
- [ ] Loki receiving logs

### Phase 4: Smoke Tests (T-15min)
Per [smoke-tests.md](../go-live/smoke-tests.md):
- [ ] Test 1: Health Check
- [ ] Test 2: Authentication
- [ ] Test 3: Database
- [ ] Test 4: MES Health
- [ ] Test 5: SSE Stream
- [ ] Test 6: Tenant Isolation
- [ ] Test 7: Frontend
- [ ] Test 8: Monitoring

### Phase 5: Canary (T+0 → T+60min)
Per [canary.md](../go-live/canary.md):
- [ ] 10% traffic: T+0 → T+15min → PROMOTE / ROLLBACK
- [ ] 50% traffic: T+15 → T+30min → PROMOTE / ROLLBACK
- [ ] 100% traffic: T+30 → T+60min → GO-LIVE COMPLETE

## Post-Go-Live

- [ ] Day 0 runbook executed (see DAY-0_RUNBOOK.md)
- [ ] Day 1 monitoring checkpoints (see DAY-1_MONITORING.md)
- [ ] Week 1 stabilization (see WEEK-1_STABILIZATION.md)
- [ ] First 24h monitoring (see first-24h-monitoring.md)
