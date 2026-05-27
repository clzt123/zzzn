# MES Integration Validation Report

> Generated: 2026-05-27 | Target: Foxconn MES API v2.1 | Status: PENDING_EXECUTION

## Test Summary

| Category | Tests | Status |
|---|---|---|
| Field Mapping (DefectCode→DefectCategory) | 9 | PENDING |
| Field Mapping (EquipmentState) | 5 | PENDING |
| Field Mapping (LotStatus) | 3 | PENDING |
| Adapter Properties | 3 | PENDING |
| DTO Mapping (raw→typed) | 12 | PENDING |
| Circuit Breaker FSM | 6 | PENDING |
| Backoff Delay | 2 | PENDING |
| HTTP Error Mapping | 4 | PENDING |
| Mocked HTTP Calls | 9 | PENDING |
| Real MES Connection (opt-in) | 4 | PENDING |
| **Total** | **57** | **PENDING** |

## Simulated Test Map

The following table documents the expected test scenario and the corresponding Foxconn MES API endpoint:

| Test | Method | Endpoint | Expected |
|---|---|---|---|
| get_work_order | GET | `/api/work-orders/{id}` | WorkOrder DTO with all fields mapped |
| list_work_orders | GET | `/api/work-orders?line={line}&limit={n}` | List of WorkOrder DTOs |
| get_defect | GET | `/api/defects/{id}` | DefectRecord with category enum |
| list_defects | GET | `/api/defects?workOrderId=X&station=Y` | List of DefectRecord DTOs |
| get_inspection | GET | `/api/inspections/{id}` | InspectionRecord with type enum |
| list_inspections | GET | `/api/inspections?workOrderId=X&inspectionType=Y` | List of InspectionRecord DTOs |
| get_material_lot | GET | `/api/material-lots/{lot_number}` | MaterialLot DTO |
| get_equipment_status | GET | `/api/equipment/{id}` | EquipmentStatus DTO |
| list_equipment | GET | `/api/equipment?line={line}` | List of EquipmentStatus DTOs |
| trace_material | GET | `/api/trace/{lot_number}` | List of TraceRecord DTOs |
| health_check | GET | `/health` | 200 OK |

## Resilience Validation

### Circuit Breaker

- [ ] **FSM transitions**: closed → open (after N failures) → half_open (after recovery window) → closed
- [ ] **Threshold**: 5 consecutive failures
- [ ] **Recovery**: 60s window before probing

### Retry with Backoff

- [ ] **Max retries**: 3 (initial + 3 retries = 4 total attempts)
- [ ] **Backoff formula**: base * 2^attempt + random(0..30%)
- [ ] **Cap**: 30s maximum delay
- [ ] **Timeout**: 30s default per request

### Error Mapping

| HTTP Status | Exception | Retryable |
|---|---|---|
| 401 | MESAuthenticationError | No |
| 429 | MESRateLimitError | Yes (after Retry-After) |
| 5xx | MESConnectionError | Yes |

## Execution Instructions

```bash
# Mock mode (CI)
pytest tests/integration/mes/test_foxconn_real_adapter.py -v

# Real mode (staging environment)
MES_REAL_TEST=true \
FOXCONN_MES_BASE_URL=https://foxconn-mes-staging.example.com \
FOXCONN_MES_API_KEY=sk-xxx \
pytest tests/integration/mes/test_foxconn_real_adapter.py -v -k TestRealMESConnection
```

## Go/No-Go Criteria

- [ ] All 57 tests pass in mock mode
- [ ] Real MES connection: health_check returns true
- [ ] Real MES connection: get_work_order returns valid WorkOrder DTO
- [ ] Real MES connection: trace_material returns valid TraceRecord list
- [ ] Factory ID propagation verified in request headers
- [ ] Circuit breaker FSM transitions verified in isolation
