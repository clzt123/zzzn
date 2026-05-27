# Day 0 Runbook — Go-Live Day

> Quality AI Copilot v1.0.0 | For: Operations Team

## Timeline

```
T-60m    Infrastructure start
T-45m    Services start
T-30m    Monitoring verification
T-15m    Smoke tests
T+0      Canary start (10%)
T+15m    Canary gate 1 → 50%
T+30m    Canary gate 2 → 100%
T+60m    GO-LIVE COMPLETE
T+60-24h First 24h monitoring
```

## Detailed Steps

### T-60m: Infrastructure Start

```bash
cd /opt/quality-ai-copilot

# Start databases
docker-compose -f production/staging/docker-compose.staging.yml up -d \
  postgres neo4j milvus redis etcd minio

# Wait for health
echo "Waiting for database health checks..."
until docker ps --filter "health=healthy" \
  --filter "name=postgres" \
  --filter "name=neo4j" \
  --filter "name=milvus" \
  --filter "name=redis" | grep -q healthy; do
  sleep 5
done
echo "All databases healthy."

# Run migrations (if any pending)
alembic upgrade head
echo "Migrations complete."
```

### T-45m: Services Start

```bash
# Start application services
docker-compose -f production/staging/docker-compose.staging.yml up -d \
  api worker celery-beat embedding

sleep 15

# Verify health
curl -f https://api.quality-ai.example.com/health

# Start frontend + nginx
docker-compose -f production/staging/docker-compose.staging.yml up -d frontend nginx
```

### T-30m: Monitoring

```bash
# Verify Prometheus
curl http://localhost:9090/api/v1/query?query=up

# Verify Grafana
curl http://localhost:3000/api/health

# Verify Jaeger
curl http://localhost:16686/api/services

# Verify Loki
curl http://localhost:3100/ready
```

### T-15m: Smoke Tests

```bash
python production/go-live/smoke-tests.py
```

**Gate**: All 8 tests must pass. If any fail, STOP and investigate.

### T+0: Canary 10%

- Switch 10% of traffic to new version
- Monitor: error rate, p95 latency, SSE TTFB
- Duration: 15 minutes

### T+15m: Gate 1

**Check**: Error rate < 0.5%, latency within SLO, no tenant violations.

**Decision**: PROMOTE to 50% / ROLLBACK

### T+30m: Gate 2

**Check**: Error rate < 0.3%, latency stable, SSE connections < 250.

**Decision**: PROMOTE to 100% / ROLLBACK

### T+60m: Go-Live Complete

- [ ] All traffic on new version
- [ ] All dashboards green
- [ ] Send go-live announcement
- [ ] Begin first-24h monitoring

## Emergency Contacts

| Role | Name | Phone | Slack |
|---|---|---|---|
| Oncall Engineer | — | — | — |
| Engineering Lead | — | — | — |
| DevOps Lead | — | — | — |
