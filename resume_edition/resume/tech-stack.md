# Tech Stack Checklist

## Backend Framework

| Technology | Purpose | Proficiency |
|---|---|---|
| Python 3.11+ | Primary language | P |
| FastAPI | REST API & SSE streaming | P |
| asyncio | Async I/O for concurrent requests | P |
| Pydantic v2 | Data validation & settings | P |
| SQLAlchemy 2.0 | ORM (async mode) | P |
| Alembic | Database migration | P |
| Celery | Background task queue (report generation) | F |

## AI / ML

| Technology | Purpose | Proficiency |
|---|---|---|
| LangChain | LLM abstraction & chain primitives | P |
| LangGraph | Multi-agent state graph orchestration | P |
| LangSmith | LLM tracing & evaluation | P |
| OpenAI / Azure OpenAI | LLM provider (GPT-4o, GPT-4) | P |
| text-embedding-3-large | Embedding model | P |
| Guardrails AI | Input/output validation & sanitization | P |
| LlamaIndex | Alternative RAG framework (evaluated) | F |
| Hugging Face Transformers | Cross-encoder reranker (BGE-Reranker) | F |
| BGE-M3 | Open-source embedding (evaluated) | F |

## Data Storage

| Technology | Purpose | Proficiency |
|---|---|---|
| PostgreSQL 15 | Primary relational database | P |
| pgvector | Vector storage extension (PoC) | F |
| Milvus | Vector database for document embeddings | P |
| Neo4j | Knowledge graph for defect causality | P |
| Redis | Embedding cache & session state | P |
| MinIO (S3-compatible) | Document & artifact storage | F |

## Frontend

| Technology | Purpose | Proficiency |
|---|---|---|
| React 18 | UI framework | F |
| TypeScript | Type-safe frontend | F |
| Ant Design Pro | Enterprise UI components | F |
| EventSource API | SSE streaming consumption | F |
| React Flow | Agent workflow visualization | F |
| Monaco Editor | Report template editing | F |

## DevOps / Infra

| Technology | Purpose | Proficiency |
|---|---|---|
| Docker | Containerization | P |
| Docker Compose | Local development orchestration | P |
| Kubernetes (K8s) | Production orchestration | F |
| Helm | K8s package management | F |
| GitHub Actions | CI/CD pipelines | P |
| Nginx | Reverse proxy & SSE connection management | F |
| Poetry | Python dependency management | P |

## Observability

| Technology | Purpose | Proficiency |
|---|---|---|
| OpenTelemetry | Distributed tracing (Agent spans, LLM calls, DB queries) | P |
| Prometheus | Metrics collection (request rate, latency, token usage) | P |
| Grafana | Dashboards & alerting | P |
| ELK (Elasticsearch + Logstash + Kibana) | Centralized logging | F |
| Sentry | Error tracking & alerting | F |
| LangSmith | LLM-specific observability | P |

## Testing

| Technology | Purpose | Proficiency |
|---|---|---|
| pytest | Unit & integration tests | P |
| pytest-asyncio | Async test support | P |
| Locust | Load testing (SSE connections) | F |
| Golden Dataset (200+ samples) | Prompt regression testing | P |
| LLM-as-Judge (custom) | Automated output quality scoring | P |
| GitHub Actions CI check | Prompt regression gate | P |

---

**Proficiency Legend:**
- **P (Proficient):** Can design, implement, and troubleshoot independently; deep understanding of internals and best practices.
- **F (Familiar):** Have practical experience using the technology; can work with existing code and configurations; may need reference docs for advanced use cases.
