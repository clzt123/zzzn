# Capacity Planning Model

> Quality AI Copilot v1.0.0 | Generated: 2026-05-27 | Based on: Synthetic Benchmarks + Infrastructure Audit

## 1. Workload Characterization

### Per-Request Resource Profile

| Workflow | CPU (core·s) | Memory (MB·s) | LLM Tokens (in+out) | Latency p95 (ms) | Cost ($/call) |
|---|---|---|---|---|---|
| Copilot Chat (SSE) | 0.05 | 10 | 600+300 | 6,819 | $0.00017 |
| RCA Analysis | 0.3 | 50 | 1200+800 | 12,826 | $0.00241 |
| RAG Retrieval | 0.01 | 5 | 150+0 (embedding) | 197 | $0.00 |
| Tool Execution (SQL+MES) | 0.05 | 10 | 200+500 | 774 | $0.00017 |
| Report 8D | 0.5 | 80 | 800+2000 | 19,498 | $0.00482 |
| Report Daily Brief | 0.2 | 30 | 400+800 | 7,877 | $0.00028 |

### Workload Mix Assumption

| Workflow | % of Traffic |
|---|---|
| Copilot Chat (SSE) | 50% |
| Tool Execution | 20% |
| RCA Analysis | 15% |
| RAG Retrieval | 10% |
| Report Generation | 5% |

## 2. Concurrency Models

### 100 Concurrent Users

| Metric | Value |
|---|---|
| Requests/sec (peak) | ~10-15 |
| SSE connections | ≤100 |
| RCA concurrent | ≤10 |
| API instances needed | 1-2 |
| Worker instances needed | 1-2 |

**Hardware**:
- API: 2 vCPU, 4 GB (2 instances)
- PostgreSQL: 2 vCPU, 8 GB
- Neo4j: 4 vCPU, 16 GB
- Redis: 1 GB
- Monthly LLM Cost: ~$2,500

### 500 Concurrent Users (Target Production)

| Metric | Value |
|---|---|
| Requests/sec (peak) | ~50-100 |
| SSE connections | ≤500 (capacity ceiling) |
| RCA concurrent | ~20 (DeepSeek API limit) |
| API instances needed | 2-4 |
| Worker instances needed | 2-4 |

**Hardware**:
- API: 4 vCPU, 8 GB (4 instances) — see autoscaling-strategy.md
- PostgreSQL: 4 vCPU, 16 GB + read replica
- Neo4j: 8 vCPU, 32 GB
- Milvus: 8 vCPU, 32 GB (2-node cluster recommended)
- Redis: 4 GB + Sentinel HA
- Monthly LLM Cost: ~$12,600

### 1000 Concurrent Users (Growth Target)

| Metric | Value |
|---|---|
| Requests/sec (peak) | ~100-200 |
| SSE connections | ≤1000 (needs capacity expansion) |
| RCA concurrent | ~20 (DeepSeek bottleneck — needs negotiation) |
| API instances needed | 4-8 |
| Worker instances needed | 4-8 |

**Hardware**:
- API: 8 vCPU, 16 GB (8 instances)
- PostgreSQL: 8 vCPU, 32 GB + 2 read replicas
- Neo4j: 16 vCPU, 64 GB (or cluster)
- Milvus: 16 vCPU, 64 GB (4-node cluster)
- Redis: 8 GB + Sentinel HA + cluster sharding
- Monthly LLM Cost: ~$25,200

## 3. Multi-Factory Scenario

For N factories, resources scale as:

| Layer | Scaling Factor | Notes |
|---|---|---|
| PostgreSQL | N (separate DB or schema) | factory_id index prevents cross-factory scan |
| Neo4j | N (separate graph or subgraph) | Factory node roots scoped |
| Milvus | N (partitions per factory) | Partition key = factory_id |
| Redis | N (key prefix) | `{factory_id}:{resource}:{id}` |
| API | ~1.2x (shared with factory routing) | Most compute is per-request, not per-factory |
| LLM Cost | ≈N (per-factory token consumption) | No cross-factory token sharing |

## 4. PostgreSQL Connection Pool Sizing

```
connections = (uvicorn_workers × pool_size) + (celery_workers × pool_size) + overhead
```

| Environment | Uvicorn Workers | Celery Workers | Pool Size | Total Connections |
|---|---|---|---|---|
| Staging (2 API + 2 Worker) | 4 | 8 | 10 | ~120 |
| Production (4 API + 4 Worker) | 8 | 16 | 10 | ~260 |
| 1000 Users (8 API + 8 Worker) | 16 | 32 | 10 | ~520 |

**pgBouncer recommended for >200 connections.**

## 5. Redis Memory Growth

| Data Type | Size per Entry | Count (500 users) | Total |
|---|---|---|---|
| Session cache | 2 KB | 500 | 1 MB |
| RCA result cache | 10 KB | 1000 | 10 MB |
| RAG embeddings cache | 5 KB | 5000 | 25 MB |
| Rate limit buckets | 100 B | 500 | 0.05 MB |
| Celery task results | 2 KB | 1000 | 2 MB |
| **Total per factory** | | | **~40 MB** |
| **4 factories** | | | **~160 MB** |

**2 GB Redis maxmemory sufficient for up to 10 factories.**

## 6. Neo4j Traversal Saturation

| Traversal Depth | Nodes Touched | Latency (ms) | Notes |
|---|---|---|---|
| 1 hop | ~10 | <50 | Direct relationships |
| 2 hops | ~100 | <100 | Material path |
| 3 hops | ~500 | <250 | Trace chain |
| 4 hops (limit) | ~2000 | <500 | RCA deep trace |
| 5+ hops | exponential | >2000 | **MITIGATED — capped at 4** |

## 7. Milvus Vector Scaling

| Metric | 1M Vectors | 10M Vectors | 100M Vectors |
|---|---|---|---|
| Storage (IVF_FLAT) | ~1 GB | ~10 GB | ~100 GB |
| Search p95 (1 partition) | <200ms | <400ms | <800ms |
| Nodes needed | 1 | 2 | 4 |

## 8. Bottlenecks and Ceilings

| Bottleneck | Ceiling | Expansion Path |
|---|---|---|
| DeepSeek API rate | ~20 RCA concurrent | Negotiate higher tier; add local fallback model |
| SSE connections (single Nginx) | ~500 | Add Nginx instances + load balancer |
| PostgreSQL write throughput | ~2000 TPS | Add read replicas; consider Citus sharding |
| Neo4j traversal depth | 4 hops (capped) | Pre-compute materialized paths |
| Milvus single-node | ~10M vectors | Add nodes; distribute partitions |
