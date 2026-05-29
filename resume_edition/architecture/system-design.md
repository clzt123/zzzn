# System Design: Quality AI Copilot Platform

## Overview

The Quality AI Copilot is an **industrial multi-agent AI platform** that integrates with factory MES (Manufacturing Execution Systems) to provide real-time quality defect detection, root cause analysis (RCA), risk prediction, and automated reporting. It orchestrates 5 specialized AI agents via LangGraph state machines, backed by a polyglot persistence layer (PostgreSQL, Neo4j, Milvus, Redis).

## Architecture Layers

```
┌─────────────────────────────────────────────────────┐
│                   Frontend (Next.js 14)               │
│            SSE real-time streaming dashboards         │
├─────────────────────────────────────────────────────┤
│              API Gateway (FastAPI + Uvicorn)          │
│       Thin routers → Application Services → DI        │
├────────────┬────────────┬────────────┬───────────────┤
│  Copilot   │    RCA     │   Report   │  Risk/Trace   │
│ Orchestrator│Orchestrator│Orchestrator│ Orchestrators │
├────────────┴────────────┴────────────┴───────────────┤
│                  Service Layer                        │
│    LLM (Claude) │ RAG (Milvus) │ Graph (Neo4j)       │
├─────────────────────────────────────────────────────┤
│               Repository Layer (UoW)                  │
│    PostgreSQL │ Neo4j │ Milvus │ Redis               │
├─────────────────────────────────────────────────────┤
│              Domain Entities + Value Objects          │
└─────────────────────────────────────────────────────┘
```

## Core Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| API Gateway | FastAPI + Pydantic v2 | REST + SSE streaming endpoints |
| Background Workers | Celery + Redis | Async report generation, data sync |
| AI Orchestration | LangGraph | 5-agent state machine workflows |
| LLM Integration | Claude API (Anthropic) | Defect analysis, report generation |
| Vector Search | Milvus | RAG over historical defect patterns |
| Graph Analytics | Neo4j | Causal chain tracing for RCA |
| Relational Store | PostgreSQL | Quality records, audits, configuration |
| Cache Layer | Redis | Session state, rate limiting |
| Frontend | Next.js 14 + TypeScript | Real-time dashboards, chat interface |
| Monitoring | Prometheus + Grafana | Metrics, alerting, dashboards |

## Data Flow

1. MES system pushes quality inspection data via REST API
2. API Gateway validates with Pydantic v2 schemas, enqueues Celery task
3. Copilot Orchestrator (LangGraph) runs defect detection agent
4. If defect detected → RCA Orchestrator traces causal chain in Neo4j
5. Risk Orchestrator predicts future defect probability
6. Report Orchestrator generates structured report (JSON/Markdown/PDF)
7. Results streamed to frontend via SSE

## Multi-Agent Governance

- **5 specialized agents**: Copilot (detection), RCA (root cause), Report (generation), Risk (prediction), Trace (lineage)
- **Constitutional AI oversight**: All agent outputs validated against compliance rules
- **Human-in-the-loop gates**: Critical decisions require operator approval
- **Audit trail**: Every AI decision logged with SHA-256 hash for immutability

## Scale & Performance

- Target: 10,000+ quality inspections/day
- API latency p95 < 200ms
- RCA graph traversal < 2s for 6-hop causal chains
- RAG retrieval < 500ms over 1M+ vector embeddings
- 99.9% uptime target for production deployment
