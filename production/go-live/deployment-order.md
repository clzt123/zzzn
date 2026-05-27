# Production Deployment Order

> Quality AI Copilot v1.0.0 — Staging → Production Go-Live Sequence

## Prerequisites

- [x] RC-1 audit passed (CONDITIONAL_GO)
- [ ] Staging environment provisioned
- [ ] SSL certificates provisioned for staging + production domains
- [ ] DeepSeek API key with production rate limits
- [ ] Foxconn MES staging endpoint accessible
- [ ] All secrets populated in `.env.staging` (NOT checked in)

## Phase 1: Infrastructure (T-60min)

```bash
# 1. Validate compose syntax
docker-compose -f production/staging/docker-compose.staging.yml config

# 2. Start databases first
docker-compose -f production/staging/docker-compose.staging.yml up -d postgres neo4j milvus redis etcd minio

# 3. Wait for health checks
docker-compose -f production/staging/docker-compose.staging.yml ps

# 4. Run database migrations
alembic upgrade head
```

**Smoke Test**: `docker-compose ps` shows all DB services healthy.

## Phase 2: Services (T-45min)

```bash
# 5. Start application services
docker-compose -f production/staging/docker-compose.staging.yml up -d api worker celery-beat embedding

# 6. Wait for health
sleep 15
curl -f https://staging.quality-ai.example.com/health

# 7. Start frontend + nginx
docker-compose -f production/staging/docker-compose.staging.yml up -d frontend nginx
```

**Smoke Test**: `curl https://staging.quality-ai.example.com/health` → `{"status":"ok","version":"1.0.0"}`

## Phase 3: Monitoring (T-30min)

```bash
# 8. Start monitoring stack
docker-compose -f production/staging/docker-compose.staging.yml up -d prometheus grafana loki otel-collector jaeger
```

**Smoke Test**: Grafana login at `https://staging.quality-ai.example.com:3000` — dashboards loading.

## Phase 4: Validation (T-15min)

```bash
# 9. Run smoke tests
python production/go-live/smoke-tests.py

# 10. Quick MES connectivity test
MES_REAL_TEST=true pytest tests/integration/mes/test_foxconn_real_adapter.py -v -k TestRealMESConnection

# 11. Quick load test (10 VU, 60s)
k6 run production/staging/load-test/k6-staging-config.js --vus 10 --duration 60s
```

**Go/No-Go Gate**: All smoke tests pass → proceed to canary rollout.

## Phase 5: Canary Rollout (T+0 → T+60min)

1. **10% traffic** → monitor 15min
2. **50% traffic** → monitor 15min
3. **100% traffic** → monitor 30min

See [canary.md](canary.md) for detailed promotion criteria.

## Rollback Trigger

If any gate fails, see [rollback.md](rollback.md).
