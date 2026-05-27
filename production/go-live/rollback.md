# Rollback Procedure

> Quality AI Copilot v1.0.0

## Rollback Decision Triggers

Initiate rollback if ANY of the following occur during canary:

1. **Error rate > 1%** for >2 consecutive minutes
2. **p95 latency > 2x SLO** for >5 consecutive minutes (API >4000ms, SSE TTFB >6000ms)
3. **Any tenant isolation breach detected**
4. **SSE connection leak** (connections climbing without bound)
5. **MES adapter circuit breaker OPEN** on all instances
6. **DeepSeek API returning persistent 5xx**

## Pre-Conditions

- [ ] Previous deployment version tagged in git (`v1.0.0-rc1`)
- [ ] Previous Docker images still available in registry
- [ ] Database migration rollback tested

## Rollback Steps

### Step 1: Stop Traffic (immediate)

```bash
# Redirect traffic to maintenance page or previous version
# If behind load balancer: switch target group to previous version
```

### Step 2: Revert Services

```bash
# If using Docker Compose:
docker-compose -f production/staging/docker-compose.staging.yml down
docker-compose -f production/docker-compose.previous.yml up -d
```

### Step 3: Database Rollback (if needed)

```bash
# Only if schema migration was part of this deploy
alembic downgrade -1

# Verify migration state
alembic current
```

### Step 4: Verify Rollback

```bash
curl -f https://staging.quality-ai.example.com/health
pytest tests/smoke/test_smoke.py -v
```

### Step 5: Notify

Send notification to:
- **#quality-ai-alerts** (Slack): "Rollback initiated — [reason]. ETA: [N] minutes."
- **PagerDuty**: Resolve open incident with note: "Rollback to v1.0.0-rc1 complete."

## Database Rollback Details

| Migration | Forward | Backward | Risk |
|---|---|---|---|
| Initial schema (v1) | CREATE TABLE | DROP TABLE | HIGH — data loss |
| Add indexes | CREATE INDEX | DROP INDEX | LOW |
| Add constraints | ALTER TABLE | ALTER TABLE | MEDIUM |

**Rule**: Never reverse a migration that drops data. Restore from backup instead.

## Post-Rollback

- [ ] Root cause analysis initiated
- [ ] Fix implemented and tested in isolation
- [ ] New RC version tagged
- [ ] Deployment order restarted from Phase 1
