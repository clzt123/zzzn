# MES Adapter Certification Workflow

> Quality AI Copilot v1.0.0 | For: New MES adapter or new factory on existing adapter type

## Certification Levels

| Level | Description | Required For |
|---|---|---|
| **L1: Connectivity** | Health check passes, auth works | Development access |
| **L2: Read Validated** | All GET methods return valid DTOs | Staging integration |
| **L3: Fully Certified** | All 11 methods tested, resilience verified, performance baselined | Production |

## Certification Steps

### Step 1: Connectivity (L1)

```bash
MES_REAL_TEST=true \
FOXCONN_MES_BASE_URL=<endpoint> \
FOXCONN_MES_API_KEY=<key> \
pytest tests/integration/mes/test_foxconn_real_adapter.py \
  -v -k TestRealMESConnection::test_real_health_check
```

**Pass**: health_check returns `true`.
**Fail**: timeout, 401, DNS failure → troubleshoot network/auth.

### Step 2: Schema Version

```bash
python -c "
import asyncio
from adapters.mes.foxconn.adapter import FoxconnMESAdapter
async def main():
    a = FoxconnMESAdapter('test')
    v = await a.get_schema_version()
    print(f'Schema version: {v}')
    assert v == 'foxconn-mes-v2.1', f'Expected v2.1, got {v}'
asyncio.run(main())
"
```

**Pass**: version matches expected.
**Fail**: version mismatch → adapter may need mapping update.

### Step 3: Read Validation (L2)

For each entity type, fetch 5 known IDs and verify DTO fields:

| Method | Test IDs | Required Fields Verified |
|---|---|---|
| get_work_order | 5 known WO IDs | work_order_id, product_code, production_line, quantity_planned |
| get_defect | 5 known defect IDs | defect_id, defect_code, category (mapped), station |
| get_inspection | 5 known insp IDs | inspection_id, inspection_type (mapped), yield_rate |
| get_material_lot | 5 known lot numbers | lot_number, material_code, status (mapped) |
| get_equipment_status | 5 known equipment IDs | equipment_id, state (mapped), production_line |
| trace_material | 3 known lot numbers | trace_id, stations_passed, component_lots |

**Pass**: All 28 spot checks return valid, non-empty DTOs.
**Fail**: Missing fields, mapping errors → update field_mapping.py.

### Step 4: Field Mapping Validation

```bash
pytest tests/integration/mes/test_foxconn_real_adapter.py \
  -v -k "TestDefectCodeMapping or TestEquipmentStateMapping or TestLotStatusMapping"
```

**Pass**: 17/17 mapping tests pass.
**Fail**: Unknown defect codes, state codes, or status codes → update mapping constants.

### Step 5: Resilience Validation (L3)

```bash
pytest tests/integration/mes/test_foxconn_real_adapter.py \
  -v -k "TestCircuitBreaker or TestBackoffDelay or TestHTTPErrorMapping"
```

**Pass**: Circuit breaker FSM transitions verified, backoff capped at 30s, HTTP errors mapped correctly.
**Fail**: Resilience patterns not working → check BaseMESAdapter configuration.

### Step 6: Factory ID Propagation

- [ ] X-Factory-Id header present in all MES requests
- [ ] MES responses scoped to correct factory
- [ ] Cross-factory access rejected by MES (if supported)

### Step 7: Performance Baseline

```bash
python -c "
import asyncio, time
from adapters.mes.foxconn.adapter import FoxconnMESAdapter

async def bench():
    a = FoxconnMESAdapter('lonhua')
    methods = ['get_work_order', 'get_defect', 'get_inspection', 
               'get_material_lot', 'get_equipment_status', 'trace_material']
    test_args = ['WO-001', 'DEF-001', 'INSP-001', 'LOT-001', 'EQ-001', 'LOT-001']
    
    for method, arg in zip(methods, test_args):
        latencies = []
        for _ in range(20):
            start = time.monotonic()
            try:
                await getattr(a, method)(arg)
                latencies.append((time.monotonic() - start) * 1000)
            except Exception as e:
                print(f'{method}: ERROR — {e}')
                break
        if latencies:
            latencies.sort()
            n = len(latencies)
            p50 = latencies[int(n*0.50)]
            p95 = latencies[int(n*0.95)]
            print(f'{method}: p50={p50:.0f}ms, p95={p95:.0f}ms ({len(latencies)} calls)')
    await a.close()

asyncio.run(bench())
"
```

**Target**: p95 < 5000ms for GET methods, < 10000ms for trace_material.

## Certification Report

```bash
python scripts/mes_certification_report.py \
  --factory <factory_id> \
  --adapter foxconn \
  --output production/factory-onboarding/reports/<factory_id>-mes-certification.json
```

## Certification Decision

| Level | Criteria | Decision |
|---|---|---|
| L1: Connectivity | Step 1 passes | Approved for development |
| L2: Read Validated | Steps 1-4 pass | Approved for staging |
| L3: Fully Certified | Steps 1-7 pass | **Approved for production** |
