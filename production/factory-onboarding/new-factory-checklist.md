# New Factory Onboarding Checklist

> Quality AI Copilot v1.0.0 | Framework v1.0.0

## Pre-Onboarding

### Business Approval
- [ ] Factory ID assigned (e.g., `tianjin`, `kunshan`, `dongguan`)
- [ ] Factory name registered in tenant configuration
- [ ] MES endpoint URL documented
- [ ] MES API credentials provisioned
- [ ] Data residency requirements documented
- [ ] User count estimate provided
- [ ] Production lines list provided
- [ ] Service activation date confirmed

### Technical Prerequisites
- [ ] Factory ID added to `TENANT__FACTORY_IDS` in environment config
- [ ] MES adapter type determined (foxconn / dispatch / other)
- [ ] MES endpoint connectivity test (firewall whitelist)
- [ ] SSL certificate for MES endpoint (if applicable)
- [ ] Network latency to MES endpoint measured (<100ms recommended)

## Tenant Provisioning

### Database Setup
```sql
-- PostgreSQL: factory_id column exists on all tables, no schema change needed
-- Verify tenant isolation:
SELECT factory_id, COUNT(*) FROM work_orders WHERE factory_id = 'new_factory';
-- Expected: 0 (empty, ready for data)
```

### Milvus Setup
```bash
python scripts/milvus_admin.py \
  --action create-partition \
  --collection defect_patterns \
  --partition new_factory
```

### Redis Setup
```bash
# Key prefix is automatic: {factory_id}:{resource}:{id}
# No setup needed — verify scoping:
docker exec staging-redis-1 redis-cli KEYS "new_factory:*"
# Expected: (empty list)
```

### Neo4j Setup
```cypher
CREATE (:Factory {id: 'new_factory', name: '新工厂', onboarded_at: datetime()})
```

### Alert Configuration
- [ ] Grafana dashboard filter for new factory
- [ ] Factory-specific alert thresholds configured
- [ ] SLO monitoring configured (same targets, per-factory view)

## MES Adapter Certification

Per [mes-adapter-certification-workflow.md](mes-adapter-certification-workflow.md):

- [ ] Step 1: Connectivity test (`health_check()` returns true)
- [ ] Step 2: Schema version match (`get_schema_version()`)
- [ ] Step 3: Read validation (5 spot-check queries per method)
- [ ] Step 4: Field mapping validation (raw→DTO correct for all 6 entity types)
- [ ] Step 5: Resilience validation (circuit breaker, retry, timeout)
- [ ] Step 6: Factory ID propagation (X-Factory-Id in all MES requests)
- [ ] Step 7: Performance baseline (p50/p95 latency for 100 calls per method)

## Knowledge Ingestion

### SOP/FMEA Pipeline
```bash
# Ingest factory-specific process knowledge
python scripts/load_knowledge.py \
  --factory new_factory \
  --source /data/new_factory/sop/ \
  --source /data/new_factory/fmea/ \
  --chunk-size 500 \
  --overlap 50
```

### Seed Data Validation
```bash
python scripts/seed_data.py --factory new_factory --validate
```

## Security Validation

- [ ] Tenant isolation test: `pytest tests/security/isolation_testing/ -v -k "new_factory"`
- [ ] Cross-factory access blocked (new factory cannot access existing factory data)
- [ ] Existing factories cannot access new factory data
- [ ] Guardrails active for new factory (InputGuard + OutputGuard + HallucinationDetector)
- [ ] Rate limiting applied (60 req/min per user)

## Smoke Tests

```bash
export TEST_FACTORY=new_factory
python production/go-live/smoke-tests.py
```

- [ ] Test 1: Health Check
- [ ] Test 2: Authentication (factory-scoped)
- [ ] Test 3: MES Connectivity
- [ ] Test 4: RAG Retrieval (factory-scoped)
- [ ] Test 5: SSE Streaming
- [ ] Test 6: Tenant Isolation (cross-factory rejection)
- [ ] Test 7: Report Generation

## Go-Live

- [ ] Factory added to tenant config deployed to staging
- [ ] All smoke tests pass
- [ ] First user logged in successfully
- [ ] First RCA analysis completed
- [ ] First copilot chat streamed
- [ ] 24h monitoring passed (no anomalies)
- [ ] Onboarding report filed: `production/factory-onboarding/reports/new_factory-onboarding-YYYY-MM-DD.md`

## Onboarding Record

| Field | Value |
|---|---|
| Factory ID | — |
| Factory Name | — |
| MES Type | — |
| Onboarding Date | — |
| Onboarded By | — |
| Smoke Tests Result | — |
| Issues Found | — |
