# Benchmark Summary

## Test Environment

| Parameter | Value |
|-----------|-------|
| CPU | Intel i9-13900K (24 cores) |
| RAM | 64 GB DDR5 |
| GPU | NVIDIA RTX 4090 (24 GB VRAM) |
| OS | Ubuntu 22.04 LTS |
| Python | 3.13.5 |
| Databases | PostgreSQL 16, Neo4j 5, Milvus 2.4, Redis 7 |

## API Performance

| Endpoint | Avg (ms) | p50 (ms) | p95 (ms) | p99 (ms) | Throughput (req/s) |
|----------|----------|----------|----------|----------|--------------------|
| POST /inspections | 45 | 38 | 89 | 142 | 220 |
| POST /rca | 1,240 | 980 | 2,860 | 4,100 | 18 |
| POST /reports | 3,420 | 2,800 | 7,500 | 9,800 | 8 |
| GET /inspections/:id | 12 | 10 | 28 | 52 | 850 |
| GET /inspections (list, page=20) | 35 | 30 | 72 | 110 | 310 |
| SSE /stream | 15 (first byte) | 12 | 35 | 60 | 500 conn |

## AI Orchestrator Performance

| Orchestrator | Median Steps | Median Latency (s) | p95 Latency (s) | Token Usage (avg) |
|-------------|-------------|-------------------|-----------------|-------------------|
| Copilot | 4 | 1.2 | 2.8 | 1,850 |
| RCA | 6 | 1.8 | 4.2 | 3,200 |
| Report | 8 | 3.5 | 8.0 | 5,500 |
| Risk | 3 | 0.8 | 1.5 | 950 |
| Trace | 2 | 0.3 | 0.6 | 450 |

## Database Performance

| Database | Operation | Avg Latency | p95 Latency | Notes |
|----------|-----------|-------------|-------------|-------|
| PostgreSQL | INSERT inspection | 3ms | 8ms | With index on timestamp |
| PostgreSQL | SELECT with JOIN (3 tables) | 18ms | 42ms | Query cache warm |
| Neo4j | 6-hop causal traversal | 420ms | 1,200ms | Indexed on Defect.id |
| Neo4j | Similarity search (10 neighbors) | 85ms | 210ms | Node embedding index |
| Milvus | Vector search (top 10, 1536-dim) | 180ms | 450ms | nprobe=16, IVF_FLAT |
| Milvus | Batch insert (1,000 vectors) | 2,400ms | 5,800ms | Async flush |
| Redis | GET (cached RCA result) | 0.8ms | 2.1ms | Local Redis |
| Redis | INCR (rate limit counter) | 0.3ms | 0.9ms | Pipeline mode |

## AI Model Performance

| Model | Task | Accuracy | F1 Score | Latency (avg) |
|-------|------|----------|----------|---------------|
| Claude Opus 4 | Defect classification | 96.8% | 0.954 | 1.8s |
| Claude Opus 4 | RCA narrative generation | 92.3% | 0.887 | 3.2s |
| Claude Opus 4 | Report section generation | 94.1% | 0.912 | 2.5s |
| text-embedding-3-large | Defect embedding (1536-dim) | N/A | N/A | 120ms |

## Load Test Results

| Scenario | Users | Duration | Pass Rate | Avg Latency |
|----------|-------|----------|-----------|-------------|
| API baseline | 50 | 5 min | 100% | 52ms |
| API moderate | 200 | 10 min | 99.8% | 89ms |
| API peak | 500 | 5 min | 98.5% | 210ms |
| SSE connections | 1,000 | 10 min | 99.9% | 18ms (first byte) |
| Mixed workload | 300 | 15 min | 99.2% | 145ms |

## Resource Utilization (Under Load)

| Component | CPU | Memory | Network I/O |
|-----------|-----|--------|-------------|
| API Server (per pod) | 45% | 1.8 GiB | 120 Mbps |
| SSE Server (per pod) | 35% | 1.2 GiB | 85 Mbps |
| Celery Worker (per pod) | 78% | 5.2 GiB | 45 Mbps |
| PostgreSQL | 28% | 8.4 GiB | 95 Mbps |
| Neo4j | 42% | 10.1 GiB | 60 Mbps |
| Milvus | 55% | 18.5 GiB | 30 Mbps |
| Redis | 12% | 1.8 GiB | 110 Mbps |
