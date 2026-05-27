# Smoke Tests (5-Minute Verification)

> Quality AI Copilot v1.0.0 — Post-deployment validation

## Prerequisites

```bash
export STAGING_URL=https://staging.quality-ai.example.com
export TEST_FACTORY=lonhua
export TOKEN=""  # acquired below
```

## Test 1: Health Check (15s)

```bash
curl -f $STAGING_URL/health
# Expected: {"status":"ok","version":"1.0.0"}
```

## Test 2: Authentication (30s)

```bash
TOKEN=$(curl -s -X POST $STAGING_URL/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test"}' | jq -r '.token')
echo "Token acquired: ${TOKEN:0:20}..."
```

## Test 3: Database Connectivity (30s)

```bash
curl -s $STAGING_URL/api/v1/rca/analyze \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -H "X-Factory-Id: $TEST_FACTORY" \
  -d '{"symptom":"test connectivity","mode":"knowledge_only"}' | jq .
# Expected: JSON response (may be empty results, but NOT connection error)
```

## Test 4: MES Health Check (30s)

```bash
curl -s $STAGING_URL/api/v1/trace/health \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-Factory-Id: $TEST_FACTORY" | jq .
# Expected: {"status":"ok"} or {"mes_status":"healthy"}
```

## Test 5: SSE Streaming (60s)

```bash
curl -N -s $STAGING_URL/api/v1/copilot/chat/stream \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -H "X-Factory-Id: $TEST_FACTORY" \
  -d '{"query":"Hello","stream":true}' \
  --max-time 10 2>&1 | head -5
# Expected: SSE events with "event: copilot.delta.v1" lines
```

## Test 6: Tenant Isolation (30s)

```bash
# Cross-factory access should be rejected
curl -s $STAGING_URL/api/v1/rca/analyze \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -H "X-Factory-Id: INVALID_FACTORY" \
  -d '{"symptom":"test"}' | jq .
# Expected: {"success":false,"error":{"code":"INVALID_FACTORY"}}
```

## Test 7: Frontend Serving (30s)

```bash
curl -s -o /dev/null -w "%{http_code}" $STAGING_URL/
# Expected: 200
```

## Test 8: Monitoring (30s)

```bash
# Prometheus metrics endpoint
curl -s http://localhost:9090/api/v1/query?query=up | jq '.data.result[] | {job: .metric.job, status: .value[1]}'
# Expected: api, worker, etc. all "1"

# Grafana health
curl -s http://localhost:3000/api/health
# Expected: {"database":"ok"}
```

## Summary

| # | Test | Expected Time | Status |
|---|---|---|---|
| 1 | Health Check | 15s | — |
| 2 | Authentication | 30s | — |
| 3 | Database | 30s | — |
| 4 | MES Health | 30s | — |
| 5 | SSE Stream | 60s | — |
| 6 | Tenant Isolation | 30s | — |
| 7 | Frontend | 30s | — |
| 8 | Monitoring | 30s | — |
| **Total** | | **~5 min** | |

**Gate**: All 8 tests must pass before proceeding.
