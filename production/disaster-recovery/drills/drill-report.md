# Disaster Recovery Drill Report

> Quality AI Copilot v1.0.0 | Drill Date: PENDING | Drill Conductor: —

## Drill Objectives

- Verify RPO (Recovery Point Objective): ≤ 1 hour
- Verify RTO (Recovery Time Objective): ≤ 4 hours
- Verify no tenant data corruption after recovery
- Verify all services return to healthy state
- Verify SSE connections re-establish correctly

## Drill 1: PostgreSQL Restore

### Scenario
Primary PostgreSQL instance fails. Restore from latest backup to new instance.

### Procedure
```bash
# 1. Identify latest backup
BACKUP_FILE=$(ls -t /backups/postgres/ | head -1)

# 2. Start fresh PostgreSQL
docker-compose -f production/staging/docker-compose.staging.yml up -d postgres

# 3. Restore
docker exec -i staging-postgres-1 pg_restore \
  -U quality_ai -d quality_ai_copilot \
  --clean --if-exists < $BACKUP_FILE

# 4. Verify
docker exec staging-postgres-1 psql \
  -U quality_ai -d quality_ai_copilot \
  -c "SELECT factory_id, COUNT(*) FROM work_orders GROUP BY factory_id;"
```

### Success Criteria
- [ ] All factory data present and correct
- [ ] No cross-factory data leakage (spot check)
- [ ] Alembic migration version matches expected

### RPO / RTO
| Metric | Target | Actual | Status |
|---|---|---|---|
| RPO | ≤1 hour | — | — |
| RTO | ≤30 min | — | — |

---

## Drill 2: Neo4j Restore

### Scenario
Neo4j graph database corrupted. Restore from backup.

### Procedure
```bash
# 1. Stop Neo4j
docker-compose -f production/staging/docker-compose.staging.yml stop neo4j

# 2. Restore data directory
rm -rf /var/lib/docker/volumes/staging_neo4jdata/_data/*
cp -r /backups/neo4j/latest/* /var/lib/docker/volumes/staging_neo4jdata/_data/

# 3. Start Neo4j
docker-compose -f production/staging/docker-compose.staging.yml up -d neo4j

# 4. Verify
docker exec staging-neo4j-1 cypher-shell -u neo4j -p $NEO4J_PASSWORD \
  "MATCH (f:Factory {id:'lonhua'}) RETURN f LIMIT 1"
```

### Success Criteria
- [ ] Factory root nodes present
- [ ] Graph traversals return correct depth
- [ ] No cross-factory relationships

| Metric | Target | Actual | Status |
|---|---|---|---|
| RPO | ≤1 hour | — | — |
| RTO | ≤1 hour | — | — |

---

## Drill 3: Redis Cold Restart

### Scenario
Redis instance fails. Cold restart with empty cache.

### Procedure
```bash
# 1. Start fresh Redis
docker-compose -f production/staging/docker-compose.staging.yml up -d redis

# 2. Verify empty
docker exec staging-redis-1 redis-cli DBSIZE
# Expected: 0

# 3. Send traffic — cache should warm up automatically
# No manual intervention needed. Cache miss → fetch from primary → populate.

# 4. Verify warm
sleep 60
docker exec staging-redis-1 redis-cli DBSIZE
# Expected: >0 (cache repopulated from primary sources)
```

### Success Criteria
- [ ] No application errors during cache warm
- [ ] Cache repopulates within 60s
- [ ] Factory ID prefix isolation maintained

| Metric | Target | Actual | Status |
|---|---|---|---|
| RTO | ≤5 min | — | — |

---

## Drill 4: Milvus Rebuild

### Scenario
Milvus collection corrupted. Rebuild from source data.

### Procedure
```bash
# 1. Drop corrupted collection
python scripts/milvus_admin.py --action drop-collection --name defect_patterns

# 2. Rebuild embeddings
python scripts/load_knowledge.py --factory lonhua --rebuild

# 3. Verify
python scripts/milvus_admin.py --action stats --collection defect_patterns
```

### Success Criteria
- [ ] All factory partitions rebuilt
- [ ] Vector search returns expected results (spot check 5 queries)
- [ ] Embedding model version consistent

| Metric | Target | Actual | Status |
|---|---|---|---|
| RPO | Full rebuild (no incremental) | — | — |
| RTO | ≤2 hours (depends on data volume) | — | — |

---

## Drill 5: SSE Reconnect Recovery

### Scenario
API instance crashes mid-stream. Client reconnects.

### Procedure
```bash
# 1. Establish SSE connection
curl -N -s https://staging/api/v1/copilot/chat/stream \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Factory-Id: lonhua" \
  -d '{"query":"test","stream":true}' &

# 2. Kill the API instance serving this connection
docker-compose -f production/staging/docker-compose.staging.yml kill -s SIGKILL api

# 3. Observe client behavior
# Expected: client receives error → auto-reconnects → new stream starts

# 4. Verify new connection
# Expected: stream_id changed, factory_id still lonhua
```

### Success Criteria
- [ ] Client detects disconnection within 30s
- [ ] Reconnect to new API instance succeeds
- [ ] No cross-factory event delivery
- [ ] Stream ID is new (no replay of stale events)

| Metric | Target | Actual | Status |
|---|---|---|---|
| Detection time | ≤30s | — | — |
| Reconnect time | ≤5s | — | — |

---

## Drill 6: Worker Replay Recovery

### Scenario
Celery worker crashes with pending tasks. Tasks re-queued.

### Procedure
```bash
# 1. Submit long-running task
python -c "
from apps.worker.tasks.etl_tasks import generate_daily_report
generate_daily_report.delay('lonhua')
"

# 2. Kill worker mid-task
docker-compose -f production/staging/docker-compose.staging.yml kill -s SIGKILL worker

# 3. Observe Redis queue
docker exec staging-redis-1 redis-cli LLEN celery
# Expected: task still in queue (not acknowledged)

# 4. Start new worker
docker-compose -f production/staging/docker-compose.staging.yml up -d worker

# 5. Verify task re-executes successfully
# Check Celery Flower or worker logs
```

### Success Criteria
- [ ] Unacknowledged tasks re-queued automatically
- [ ] Re-executed task produces correct result
- [ ] No duplicate report generated (idempotency)

| Metric | Target | Actual | Status |
|---|---|---|---|
| Task re-queue | ≤1 min | — | — |
| Idempotency | No duplicates | — | — |

---

## Drill Summary

| # | Drill | RPO Target | RTO Target | RPO Actual | RTO Actual | Status |
|---|---|---|---|---|---|---|
| 1 | PostgreSQL Restore | ≤1h | ≤30min | — | — | PENDING |
| 2 | Neo4j Restore | ≤1h | ≤1h | — | — | PENDING |
| 3 | Redis Cold Restart | N/A | ≤5min | — | — | PENDING |
| 4 | Milvus Rebuild | N/A | ≤2h | — | — | PENDING |
| 5 | SSE Reconnect | N/A | ≤30s | — | — | PENDING |
| 6 | Worker Replay | N/A | ≤1min | — | — | PENDING |

## Tenant Corruption Verification

After each drill, run:
```bash
pytest tests/security/isolation_testing/tenant_isolation_test.py -v
```

- [ ] PostgreSQL: 0 leaks
- [ ] Neo4j: 0 leaks
- [ ] Milvus: 0 leaks
- [ ] Redis: 0 leaks
- [ ] SSE: 0 leaks

## Overall DR Assessment

| Metric | Result |
|---|---|
| RPO verified | PENDING |
| RTO verified | PENDING |
| Rollback correctness | PENDING |
| Tenant isolation intact after recovery | PENDING |
| DR runbook accuracy | PENDING |
| Recovery automation level | Manual (scripts exist, not automated) |

**Recommendation**: Execute all 6 drills in staging environment before production go-live.
