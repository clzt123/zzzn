# Architecture Baseline — RC-1

> Quality AI Copilot v1.0.0 | Frozen: 2026-05-27 | Snapshot of record

## 1. System Architecture (7 Layers)

```
┌─────────────────────────────────────────────────┐
│  L7: Frontend (Next.js 14)                      │
│      SSR + SSE client + React Query              │
├─────────────────────────────────────────────────┤
│  L6: API Router (FastAPI)                       │
│      REST + SSE streaming endpoints              │
│      Middleware: Tracing→Auth→Factory→Rate→Audit │
├─────────────────────────────────────────────────┤
│  L5: Application Service                        │
│      Use-case orchestration, DTO mapping         │
├─────────────────────────────────────────────────┤
│  L4: Orchestrator (LangGraph)                   │
│      Agent state machine, tool dispatch          │
├─────────────────────────────────────────────────┤
│  L3: Domain Service                             │
│      Business logic, typed AI outputs            │
├─────────────────────────────────────────────────┤
│  L2: Repository                                 │
│      SQLAlchemy (PG) / Neo4j / Milvus            │
├─────────────────────────────────────────────────┤
│  L1: Infrastructure                             │
│      PostgreSQL, Neo4j, Milvus, Redis, MES       │
└─────────────────────────────────────────────────┘
```

## 2. Cross-Cutting Concerns

| Concern | Implementation | Layer |
|---|---|---|
| Tracing | OpenTelemetry → Jaeger (7 span attributes) | All |
| Auth | JWT (HS256), Bearer token | L6 |
| Tenant Isolation | factory_id in every layer (L1-L7) | All |
| Rate Limiting | Token bucket (60 req/min per user) | L6 |
| Audit Logging | structlog JSON → Loki | All |
| Circuit Breaking | Closed→Open→HalfOpen FSM (5 failures) | MES Adapter |
| Retry | Exponential backoff + jitter (max 3 retries, 30s cap) | MES Adapter |
| UoW | Commit = point-of-no-return; rollback only before commit | L2 |

## 3. Non-Negotiable Disciplines

1. **禁止跨层调用** — All calls follow: API → AppService → Orchestrator → DomainService → Repository
2. **AI输出Typed Schema First** — All AI outputs are Pydantic/dataclass typed, never raw dicts
3. **Contract-First Frontend** — OpenAPI spec → openapi-typescript → TypeScript types
4. **Semantic Versioning** — All schemas carry `__version__ = "1.0.0"`
5. **SSE Event Versioning** — `copilot.delta.v1`, `tool_call.v1`, `orchestrator.done.v1`
6. **MES Adapter Protocol** — ABC-based dispatch, no `if/else on mes_type`
7. **Parameterized Queries** — No raw SQL/Cypher; all queries parameterized
8. **No Tool→Repository Direct** — Tools call DomainService, never Repository directly
9. **UoW Transaction Scope** — Every write operation wrapped in UnitOfWork

## 4. Data Flow

```
User Query → API Router → AuthMiddleware (JWT verify)
  → FactoryMiddleware (X-Factory-Id validate)
  → ApplicationService (use-case dispatch)
  → Orchestrator (LangGraph state machine)
  → {DomainService, ToolExecutor, RAGRetriever}
  → {Repository (PG/Neo4j/Milvus), MESAdapter (HTTP)}
  → Response (SSE stream or JSON)
  → AuditMiddleware (log)
```

## 5. Infrastructure Topology

| Service | Instances (Staging) | Instances (Production) |
|---|---|---|
| API (uvicorn) | 2 | 2-4 |
| Worker (Celery) | 2 | 2-4 |
| Celery Beat | 1 | 1 |
| Embedding (BGE-M3) | 1 | 1-2 |
| Frontend (Next.js) | 1 | 2 |
| PostgreSQL | 1 | 1P + 1R |
| Neo4j | 1 | 1 |
| Milvus | 1 | 1-2 |
| Redis | 1 | 1 + Sentinel |
| Nginx | 1 | 2 + LB |
| Prometheus | 1 | 1 |
| Grafana | 1 | 1 |
| Loki | 1 | 1 |
| Jaeger | 1 | 1 |
| OTel Collector | 1 | 1 |

## 6. External Dependencies

| Service | Provider | SLA | Fallback |
|---|---|---|---|
| DeepSeek API (LLM) | DeepSeek | — | ModelRouter → deepseek-chat |
| Foxconn MES | 富士康 Internal | — | Circuit breaker → degraded mode |
| BGE-M3 Embedding | Local (self-hosted) | — | No fallback needed |

## 7. Schema Compatibility Matrix

| Schema v1.0.0 | Backward Compatible | Forward Compatible |
|---|---|---|
| common.py | N/A (initial) | N/A |
| auth.py | N/A (initial) | N/A |
| rca.py | N/A (initial) | N/A |
| risk.py | N/A (initial) | N/A |
| trace.py | N/A (initial) | N/A |
| report.py | N/A (initial) | N/A |
| copilot.py | N/A (initial) | N/A |
| mes/models.py | N/A (initial) | N/A |

## 8. Architecture Decision Records (ADR)

| # | Decision | Rationale | Date |
|---|---|---|---|
| ADR-001 | 7-layer architecture with strict cross-layer prohibition | Prevent coupling, enable independent testing | 2026-05-15 |
| ADR-002 | Typed Schema First for all AI outputs | Prevent hallucinated field names, enable contract testing | 2026-05-15 |
| ADR-003 | MES Adapter Protocol (ABC-based) | Avoid vendor lock-in, support multi-factory | 2026-05-15 |
| ADR-004 | LangGraph for agent orchestration | State machine semantics, tool routing, retry built-in | 2026-05-15 |
| ADR-005 | DeepSeek as primary LLM | Cost ($0.14/M input), Chinese language quality, API compatibility | 2026-05-15 |
| ADR-006 | Milvus for vector search (partitioned by factory) | Tenant isolation, 200 QPS capacity, IVF_FLAT for defect patterns | 2026-05-15 |
| ADR-007 | SSE for streaming (with versioned events) | Simple client, Nginx compatible, no WebSocket upgrade complexity | 2026-05-15 |
| ADR-008 | Celery for async tasks (report, batch trace) | Mature, Redis-backed, retry built-in | 2026-05-15 |
