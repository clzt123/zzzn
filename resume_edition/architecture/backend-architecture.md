# Backend Architecture: Layered Design

## Philosophy

The backend follows a strict **layered architecture** with no cross-layer calls. Each layer only depends on the layer directly below it. This enforces separation of concerns and makes the system testable at every layer.

## Layer Stack (top to bottom)

### 1. API Layer (`apps/api/`)
- **Routers**: Thin FastAPI route handlers — no business logic
- **Dependencies**: FastAPI dependency injection for UoW, service locators
- **Application Services**: Orchestrate use cases across multiple domain services
- **SSE Endpoints**: Server-Sent Events for real-time streaming to frontend

### 2. Worker Layer (`apps/worker/`)
- **Celery Tasks**: Background job execution (report generation, data import)
- **Beat Scheduler**: Periodic tasks (model drift checks, data sync)
- **Task Routing**: Priority queues for critical vs. batch workloads

### 3. Orchestrator Layer (`orchestrators/`)
- **LangGraph State Machines**: 5 directed graphs for agent workflows
- **Node Functions**: Each graph node = one AI tool invocation
- **Conditional Edges**: Dynamic routing based on agent output quality
- **Checkpointing**: State persistence for fault recovery

### 4. Service Layer (`services/`)
- **LLM Service**: Claude API integration with prompt templates
- **RAG Service**: Milvus vector search + context assembly
- **Graph Service**: Neo4j Cypher queries for causal chain traversal
- **MES Service**: External MES system adapter
- **Quality Service**: Business rules for defect classification

### 5. Repository Layer (`repositories/`)
- **Unit of Work (UoW)**: Transaction boundary across multiple repositories
- **Postgres Repository**: SQLAlchemy 2.0 async sessions
- **Neo4j Repository**: Neo4j Python driver with parameterized Cypher
- **Milvus Repository**: pymilvus with collection management
- **Redis Repository**: Cache operations, session state

### 6. Domain Layer (`domain/`)
- **Entities**: QualityRecord, DefectCase, CausalChain, AuditLog
- **Value Objects**: QualityScore, InspectionResult, RiskLevel
- **Domain Events**: DefectDetected, RootCauseIdentified, ReportGenerated
- **No business logic in entities** — logic lives in domain services

### 7. Common Layer (`common/`)
- **Exceptions**: Typed exception hierarchy
- **Events**: EventBus with pub/sub for cross-cutting concerns
- **Middleware**: Request ID, timing, error handling
- **Security**: API key validation, rate limiting

## Cross-Cutting Concerns

| Concern | Implementation |
|---------|---------------|
| Logging | structlog with request correlation IDs |
| Metrics | Prometheus counters/histograms per endpoint |
| Tracing | OpenTelemetry spans across all layers |
| Validation | Pydantic v2 at API boundary + domain invariants |
| Caching | Redis with TTL-based invalidation |
| Error Handling | Typed exceptions → HTTP status code mapping |

## Dependency Injection Pattern

```python
# FastAPI DI — each layer resolved independently
async def get_quality_service(
    uow: UnitOfWork = Depends(get_uow),
    llm: LLMService = Depends(get_llm_service),
) -> QualityService:
    return QualityService(uow, llm)
```

## Key Design Decisions

1. **No ORM in domain layer** — Domain entities are pure Python, separate from SQLAlchemy models
2. **Repository returns domain entities** — Mapping happens at repository boundary
3. **Services are stateless** — All state managed through UoW
4. **Orchestrators own workflow logic** — Not controllers, not services
5. **API routers are <30 lines each** — All logic delegated to application services
