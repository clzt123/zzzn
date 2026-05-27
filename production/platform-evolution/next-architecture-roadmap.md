# Next Architecture Roadmap — v2.0 Target

> Quality AI Copilot | From v1.0.0 GA | Status: PLANNING | Last Updated: 2026-05-27

## Overview

v1.0.0 is a modular monolith optimized for 500 concurrent users across 5 factories. v2.0 targets 2000+ concurrent users across 20+ factories with multi-region deployment, event-driven MES integration, and cross-factory intelligence sharing. This roadmap defines the architectural evolution required — no implementation is authorized until governance approves each phase individually.

**Non-negotiable constraints that persist through all phases:**
- No cross-layer calls (7-layer discipline)
- All AI output Typed Schema First (`__version__` required)
- Tenant isolation at every boundary
- All MES access through DTO→Mapper→Domain Entity
- No raw SQL, no raw Cypher, no guardrail bypass

## 1. Event-Driven Architecture (Kafka Migration)

**Phase**: v1.2 → v1.5 | **Priority**: HIGH | **Effort**: 3 months

### Rationale

Today every MES call is synchronous: the orchestrator blocks on `mes_adapter.get_work_order()` before continuing the LangGraph traversal. This couples orchestrator throughput to MES latency (p95 ~2000ms for Foxconn). When we scale to 20 factories, tail-latency amplification will degrade RCA generation time beyond the SLO (p95 <30000ms).

### Target Architecture

```
                    ┌──────────────┐
                    │  Kafka       │
                    │  (MSK/Mirror)│
                    └──┬───┬───┬──┘
                       │   │   │
        ┌──────────────┼───┼───┼──────────────┐
        │              │   │   │              │
        ▼              ▼   ▼   ▼              ▼
   ┌─────────┐   ┌─────────┐ ┌─────────┐ ┌─────────┐
   │ MES     │   │ Quality │ │ Alert   │ │ Audit   │
   │ Ingest  │   │ Event   │ │ Engine  │ │ Log     │
   │ Service │   │ Bus     │ │         │ │ Sink    │
   └────┬────┘   └────┬────┘ └────┬────┘ └────┬────┘
        │              │           │           │
        ▼              ▼           ▼           ▼
   ┌─────────────────────────────────────────────────┐
   │              Orchestrator (LangGraph)            │
   │  ┌──────────┐  ┌──────────┐  ┌───────────────┐  │
   │  │ RCA      │  │ Copilot  │  │ Trace         │  │
   │  │ Agent    │  │ Agent    │  │ Agent         │  │
   │  └──────────┘  └──────────┘  └───────────────┘  │
   └─────────────────────────────────────────────────┘
```

### Event Catalog

| Topic | Producer | Consumer | Schema | Retention |
|---|---|---|---|---|
| `mes.work_order.created` | MES Ingest | RCA Agent, Trace Agent | `mes_work_order.v1` | 7 days |
| `mes.defect.recorded` | MES Ingest | RCA Agent, Alert Engine | `mes_defect.v1` | 7 days |
| `mes.inspection.completed` | MES Ingest | Quality Event Bus | `mes_inspection.v1` | 7 days |
| `mes.equipment.state_changed` | MES Ingest | Alert Engine | `mes_equipment.v1` | 3 days |
| `quality.rca.completed` | RCA Agent | Audit Log Sink, Analytics | `quality_rca.v1` | 90 days |
| `quality.alert.triggered` | Alert Engine | Notification Service | `quality_alert.v1` | 30 days |
| `factory.onboarding.requested` | Admin API | Tenant Provisioning | `factory_onboarding.v1` | permanent |

### Migration Path

1. **Shadow phase (v1.2)**: Kafka producers emit events alongside existing sync calls. No consumers read from Kafka yet. Validate schema compatibility.
2. **Dual-write phase (v1.3)**: RCA Agent consumes `mes.defect.recorded` events as trigger signal; still fetches work order details synchronously.
3. **Event-first phase (v1.4)**: All MES reads come from local materialized views refreshed by Kafka streams. Sync MES calls become fallback only.
4. **Full event-driven (v1.5)**: Orchestrator reacts to events; sync MES adapter deprecated.

### Schema Example: `mes_defect.v1`

```python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class MESDefectEvent(BaseModel):
    __version__: str = "1.0.0"
    event_id: str
    event_type: str = "mes.defect.recorded"
    timestamp: datetime
    factory_id: str
    work_order_id: str
    defect_code: str
    defect_category: str
    severity: str
    station_id: str
    recorded_by: str
    raw_data: dict = Field(default_factory=dict)
```

## 2. Selective Microservices Split

**Phase**: v1.3 → v2.0 | **Priority**: MEDIUM | **Effort**: 4 months

### Split Candidates

| Service | Rationale | Independent Scaling? | Data Isolation? | Priority |
|---|---|---|---|---|
| MES Ingest Service | Decouple MES polling from orchestrator; per-factory poll intervals differ | Yes — Foxconn 5s poll, BYD 30s poll | Read-only MES data, partitioned by factory_id | HIGH |
| Notification Service | Alert push (WeChat Work, DingTalk, email) has different HA requirements | Yes — bursty, low CPU | Lightweight — no domain data, just templates + targets | MEDIUM |
| Report Generation Service | Token-heavy (deepseek-reasoner), long-running (up to 60s) — starves API workers | Yes — dedicated GPU worker pool | Read-only snapshot of RCA/defect data | MEDIUM |
| Knowledge Ingestion Service | SOP/FMEA document processing is CPU-heavy (chunking, embedding) | Yes — batch workload, runs nightly | Write-heavy to Milvus, Neo4j | LOW |
| Analytics Service | Cross-factory aggregation queries are expensive; could impact OLTP | Yes — read-only, separate PG replica | Read-only, factory-scoped views | LOW |

### What Stays as Monolith

- **API Gateway + Auth**: Single entry point for SSE connections simplifies tenant routing
- **Orchestrator (LangGraph)**: Agent graphs share state; splitting would require distributed state machine
- **Guardrails**: Must be co-located with orchestrator for synchronous validation
- **Repository Layer**: Single source of truth for domain entities

### Inter-Service Contract

```
All inter-service communication uses:
- Async messaging (Kafka) for events
- gRPC with typed protobuf for request-response
- Schema version in metadata header: X-Schema-Version: 1.0.0
- factory_id in every request context
```

## 3. GPU Inference Pool

**Phase**: v1.5 → v2.0 | **Priority**: MEDIUM | **Effort**: 2 months (procurement + setup)

### Rationale

Today all LLM inference goes to DeepSeek API (deepseek-reasoner for RCA, deepseek-chat for copilot). At 2000 users generating ~4000 RCA/day, monthly API cost reaches $37,200. A local GPU pool running fine-tuned models can:
- Offload 60% of copilot chat queries to a fine-tuned 7B model
- Run embedding generation locally (currently BGE-M3 via API — this is already local)
- Enable real-time guardrail re-ranking without API latency

### Target

| Workload | Current | v2.0 Target | Model |
|---|---|---|---|
| RCA Analysis | deepseek-reasoner (API) | deepseek-reasoner (API) — keep, quality-critical | DeepSeek-R1 |
| Copilot Chat | deepseek-chat (API) | 60% local, 40% API fallback | Fine-tuned Qwen2.5-7B |
| Guardrail Re-rank | N/A (regex + API) | Local | BGE-Reranker-v2-m3 |
| Embedding | BGE-M3 (local CPU) | BGE-M3 (local GPU) | BGE-M3 fp16 |
| SOP Chunking | CPU (spaCy) | GPU batch | — |

### Hardware Spec

```
4× NVIDIA A10 (24GB) or 2× NVIDIA A100 (40GB)

Pool allocation:
- 2× A10 for Qwen2.5-7B (vLLM, 8 concurrent streams per GPU)
- 1× A10 for BGE-Reranker-v2-m3 + BGE-M3 embedding
- 1× A10 reserved for fine-tuning jobs (off-peak)

Provisioning: K8s GPU operator with MIG (Multi-Instance GPU) for A100
```

### Fine-Tuning Strategy

- **Base model**: Qwen2.5-7B-Instruct
- **Training data**: Anonymized copilot chat logs (opt-in factories only), prompt→response pairs
- **Fine-tuning method**: QLoRA (4-bit), 1-2 hours on single A100
- **Evaluation**: Side-by-side with deepseek-chat on 100 held-out queries; target >90% agreement
- **Cadence**: Monthly re-fine-tune with new data

## 4. Regional Deployment

**Phase**: v1.5 → v2.0 | **Priority**: MEDIUM | **Effort**: 3 months

### Rationale

Foxconn factories span China (Shenzhen, Zhengzhou, Chengdu, Kunshan), Vietnam, India, Mexico. v1.0 deploys in a single region (Shenzhen). For factories in Vietnam/India/Mexico, MES API latency across region boundaries adds 200-400ms per call. SSE connections across regions suffer from TCP retransmission.

### Target Topology

```
                    ┌──────────────────────┐
                    │   Global Control     │
                    │   Plane (Shenzhen)   │
                    │   ────────────────   │
                    │   - User auth (SSO)  │
                    │   - Tenant registry  │
                    │   - Global Grafana   │
                    │   - SBOM / artifact  │
                    └──────┬───────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
        ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ Region: CN   │   │ Region: SEA  │   │ Region: AMER │
│ (Shenzhen)   │   │ (Hanoi)      │   │ (Juarez)     │
│ ──────────── │   │ ──────────── │   │ ──────────── │
│ Factories:   │   │ Factories:   │   │ Factories:   │
│  Shenzhen    │   │  Bac Ninh    │   │  Juarez      │
│  Zhengzhou   │   │  Hai Phong   │   │              │
│  Chengdu     │   │              │   │              │
│  Kunshan     │   │              │   │              │
│ ──────────── │   │ ──────────── │   │ ──────────── │
│ PG (write)   │   │ PG (read     │   │ PG (read     │
│ Neo4j        │   │  replica)    │   │  replica)    │
│ Milvus       │   │ Milvus       │   │ Milvus       │
│ Redis        │   │ (local)      │   │ (local)      │
└──────┬───────┘   └──────┬───────┘   └──────┬───────┘
       │                  │                  │
       └──────────────────┼──────────────────┘
                          │
              ┌───────────┴───────────┐
              │  Cross-Region Kafka   │
              │  (MirrorMaker 2)      │
              └───────────────────────┘
```

### Data Residency

| Data Type | Residency Rule | Reason |
|---|---|---|
| PII (user names, emails) | Home region only | GDPR, PIPL |
| Factory production data | Factory's assigned region | Factory preference, latency |
| Defect codes, categories | Global (all regions) | Cross-factory pattern matching |
| Anonymized quality patterns | Global (all regions) | Federated knowledge sharing |
| Audit logs | Home region + global aggregate | Compliance |

### Routing

```
User in Vietnam → Route to SEA region
  - Auth: forwarded to Global Control Plane (Shenzhen)
  - SSE: local SEA API Gateway
  - MES: local MES Ingest Service (Bac Ninh, Hai Phong factories)
  - RAG: local Milvus (SEA replica)
  - RCA: local orchestrator (SEA region)
  - Cross-factory query: global Neo4j read replica
```

## 5. Cross-Factory Analytics

**Phase**: v1.3 → v2.0 | **Priority**: LOW | **Effort**: 3 months

### Rationale

Today each factory's data is fully isolated — this is correct for operations. But quality patterns transcend factories. A defect signature observed in Shenzhen may appear in Zhengzhou 2 weeks later. Cross-factory analytics enables predictive quality: "this defect pattern is trending across 3 factories, supply chain intervention needed."

### Data Flow

```
┌──────────┐   ┌──────────┐   ┌──────────┐
│ Factory A │   │ Factory B │   │ Factory C │
│ (raw)     │   │ (raw)     │   │ (raw)     │
└────┬─────┘   └────┬─────┘   └────┬─────┘
     │               │               │
     ▼               ▼               ▼
┌──────────────────────────────────────────┐
│         Anonymization Pipeline            │
│  - Strip factory_id → region_id          │
│  - Aggregate counts (no raw production)  │
│  - Hash work_order_id                   │
│  - Time-shift ±random(1-3 days)         │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│       Cross-Factory Analytics Store       │
│  (Separate PostgreSQL instance)           │
│  ───────────────────────────────────     │
│  - Aggregated defect trends              │
│  - Pattern signatures (vector hashes)    │
│  - RCA outcome distributions             │
│  - Cross-factory correlation graphs      │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│         Analytics Dashboard               │
│  (Grafana, factory-scoped views)         │
└──────────────────────────────────────────┘
```

### Privacy Guarantees

1. No raw production data leaves factory boundary
2. Aggregation threshold: minimum 5 records before any statistic is published
3. Each factory must opt-in to cross-factory sharing (feature flag per factory)
4. Anonymization pipeline is audited monthly
5. Factory can withdraw data within 30 days (GDPR right-to-deletion)

### Cross-Factory Queries

```sql
-- Example: defect trend across opt-in factories
SELECT
  region_id,
  defect_category,
  DATE_TRUNC('week', timestamp) as week,
  COUNT(*) as incident_count
FROM cross_factory.anonymized_defects
WHERE timestamp > NOW() - INTERVAL '90 days'
GROUP BY region_id, defect_category, DATE_TRUNC('week', timestamp)
HAVING COUNT(*) >= 5  -- aggregation threshold
ORDER BY week DESC, incident_count DESC;
```

## 6. Federated Knowledge Graph

**Phase**: v2.0 | **Priority**: LOW | **Effort**: 4 months

### Rationale

Today each factory has its own Neo4j knowledge graph (SOPs, FMEA, defect causality chains). The knowledge is duplicated across factories but not shared. A maintenance procedure perfected in Zhengzhou should be discoverable by engineers in Chengdu — without copying the raw graph data.

### Architecture

```
┌──────────────────────────────────────────────────┐
│              Federation Layer                     │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  │
│  │ Factory A  │  │ Factory B  │  │ Factory C  │  │
│  │ Neo4j      │  │ Neo4j      │  │ Neo4j      │  │
│  │ (private)  │  │ (private)  │  │ (private)  │  │
│  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘  │
│        │                │                │        │
│        ▼                ▼                ▼        │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    │
│  │ Graph    │    │ Graph    │    │ Graph    │    │
│  │ Embedding│    │ Embedding│    │ Embedding│    │
│  │ Service  │    │ Service  │    │ Service  │    │
│  └─────┬────┘    └─────┬────┘    └─────┬────┘    │
│        │                │                │        │
│        └────────────────┼────────────────┘        │
│                         │                         │
│                         ▼                         │
│              ┌──────────────────┐                 │
│              │ Federation Hub   │                 │
│              │ (Vector Index of │                 │
│              │  Graph Embeddings│                 │
│              │  + Cypher Query  │                 │
│              │  Translator)     │                 │
│              └──────────────────┘                 │
└──────────────────────────────────────────────────┘
```

### How It Works

1. **Graph Embedding**: Each factory's graph is embedded via GraphSAGE or Node2Vec into 256-dim vectors. The embedding captures the *structure* of the knowledge (which SOP connects to which defect), not the raw content.
2. **Federation Hub**: A central Milvus collection stores these graph embeddings indexed by factory_id + node_type + embedding_vector.
3. **Cross-Factory Query**: When Factory A queries "how to solve defect D-0421," the federation hub:
   - Searches Factory A's local graph (primary)
   - If no strong match: searches federation hub for similar graph structures in other factories
   - Returns: "Factory B has a similar defect→SOP pattern (relevance: 0.87). Request access to view details."
4. **Access Control**: Factory A cannot directly read Factory B's graph. It sees anonymized similarity scores. Factory B must approve the knowledge sharing request.

### Privacy Model

```
┌────────────────────────────────────────┐
│ Level    │ Visible to Other Factories  │
├──────────┼─────────────────────────────┤
│ L0: Raw  │ Nothing                     │
│ L1: Hash │ Graph embedding (256-dim)   │
│ L2: Agg  │ Anonymized pattern count    │
│ L3: Link  │ "Factory B has this"       │
│ L4: Full │ Requires B's explicit grant │
└────────────────────────────────────────┘
```

## 7. Evolution Phases Summary

| Phase | Version | Key Changes | Target Users | Timeline |
|---|---|---|---|---|
| **Current** | v1.0.0 GA | Modular monolith, 5 factories, 500 users | Foxconn pilot | Now |
| **v1.1** | v1.1.0 | Prompt compression, cache optimization, token savings | 500 users | +1 month |
| **v1.2** | v1.2.0 | Kafka shadow, MES event schema v1, factory onboarding automation | 500-800 users | +2 months |
| **v1.3** | v1.3.0 | Kafka dual-write, cross-factory analytics alpha, notification service split | 800 users | +4 months |
| **v1.4** | v1.4.0 | Event-first MES, report service split, regional SEA deployment | 800-1200 users | +6 months |
| **v1.5** | v1.5.0 | Full event-driven, GPU pool operational, regional AMER deployment | 1200 users | +8 months |
| **v2.0** | v2.0.0 | Federated knowledge graph, 20+ factories, 2000+ users | 2000+ users | +12 months |

## 8. Risk Register

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| Kafka operational complexity | Medium | High | Start with managed Kafka (Confluent/MSK); dedicated SRE training |
| Microservices split causes data inconsistency | Medium | High | Event sourcing + transactional outbox pattern; idempotent consumers |
| GPU procurement delay (A100 shortage) | High | Medium | Design for A10 fallback; reserve cloud GPU instances |
| Cross-region data residency violation | Low | Critical | Legal review per region; data residency audit before each regional deploy |
| Federated graph privacy leak | Low | Critical | Differential privacy (ε=1.0); external security audit before enabling |
| Factory refuses cross-factory sharing | High | Low | Opt-in design; local-only mode fully supported; no degradation for non-participants |

## 9. Governance Gates

Each phase must pass these gates before implementation begins:

- [ ] **Architecture Review**: Full ARC (Architecture Review Checklist) completed
- [ ] **Schema Impact**: All new schemas versioned; breaking changes have migration plan
- [ ] **Security Review**: Red team exercise for new attack surface (Kafka, gRPC, cross-region)
- [ ] **Tenant Isolation**: Verify no cross-factory data leakage in new architecture
- [ ] **Cost Model**: Updated TCO projection including new infrastructure
- [ ] **Rollback Plan**: Each phase must be independently rollback-able
- [ ] **Staging Validation**: Full staging deployment before any production change

## 10. Decision Log

| Date | Decision | Rationale | Reversible? |
|---|---|---|---|
| 2026-05-27 | Kafka over RabbitMQ | Stronger schema registry (Avro), better MirrorMaker geo-replication, existing Foxconn infra uses Kafka | Yes (until v1.4) |
| 2026-05-27 | gRPC for inter-service (not REST) | Typed protobuf aligns with Typed Schema First discipline; better performance for internal calls | Yes (until v1.3) |
| 2026-05-27 | Keep orchestrator as monolith | LangGraph state machine split is high-risk, low-reward at current scale | Revisit at v1.5 |
| 2026-05-27 | Managed Kafka (Confluent) for production | Reduces operational burden; SRE team not yet Kafka-trained | Revisit at v2.0 |
