# Platform Optimization Strategy

> Quality AI Copilot v1.0.0 | Target: 500→1000 user scalability

## 1. Prompt Compression

### Current State
- RCA prompts: ~1200 input tokens (includes full context)
- Copilot prompts: ~600 input tokens
- Report prompts: ~800-1200 input tokens

### Target
- RCA: ≤800 tokens (33% reduction) — save $0.22/1k calls
- Copilot: ≤400 tokens (33% reduction) — save $0.03/1k calls
- Report: ≤600 tokens (25% reduction) — save $0.11/1k calls

### Techniques
- [x] System prompt templating (Jinja2) — avoid repetition
- [ ] Dynamic context window: include only relevant SOP/FMEA sections
- [ ] Multi-turn compression: summarize prior turns for long conversations
- [ ] RAG result summarization: return top-3 results, not top-10
- [ ] Few-shot example pruning: keep 2 examples, not 5

## 2. Cache Strategy

### Current Cache Layers

| Cache | Hit Rate | TTL | Size |
|---|---|---|---|
| RCA results | — (new) | 1 hour | — |
| RAG embeddings | — (new) | 24 hours | — |
| MES responses | — (new) | 5 minutes | — |
| Session data | — | Session duration | — |

### Target Hit Rates

| Cache | Target Hit Rate | Expected Savings |
|---|---|---|
| RCA results | 40% (same defect reoccurs) | $0.96/1k calls |
| RAG embeddings | 80% (static knowledge) | Near-zero compute cost |
| MES responses | 60% (same WO queried multiple times) | 60% MES latency reduction |

### Implementation Notes
- RCA cache key: `rca:{factory_id}:{defect_code}:{symptom_hash}`
- Avoid caching stale MES data (5-min TTL aligns with MES update frequency)
- Cache invalidation: per-factory, per-resource-type

## 3. Vector Recall Quality

### Current
- BGE-M3 embeddings, 1024-dim
- IVF_FLAT index
- Top-K = 10

### Improvement Levers
- [ ] Experiment with reranker (BGE-Reranker-v2-m3) for top-5 from top-20
- [ ] Tune chunk size: current 500 chars → test 300 and 800
- [ ] Evaluate hybrid search (dense + BM25 keyword) for defect codes
- [ ] Milvus index type: IVF_FLAT → IVF_PQ (compression) for >10M vectors
- [ ] Recall@10 benchmark: target >95%

## 4. Neo4j Traversal Efficiency

### Current
- 4-hop depth limit
- Materialized paths pre-computed
- Page cache: 8 GB (staging)

### Improvement Levers
- [ ] Identify hot traversal patterns → pre-compute as relationships
- [ ] Neo4j query profiling: `EXPLAIN` and `PROFILE` on top-10 queries
- [ ] Index recommendations: compound indexes on frequently filtered properties
- [ ] Page cache hit rate monitoring: target >90%

## 5. SSE Throughput

### Current
- 500 connections per Nginx instance
- TTFB p95: 2,211ms (synthetic)
- No connection multiplexing

### Improvement Levers
- [x] Nginx `proxy_buffering off` for SSE (already configured)
- [ ] HTTP/2 multiplexing: enable server push for inter-token delivery
- [ ] Connection pooling: reuse backend connections
- [ ] Auto-disconnect idle >5min (planned)
- [ ] SSE event batching: combine small deltas into single flush

## 6. Token Reduction Strategy

### Quick Wins (v1.1)

| Technique | Expected Savings | Implementation Effort |
|---|---|---|
| System prompt compression | 10% input tokens | Low (prompt engineering) |
| Few-shot pruning | 20% input tokens | Low (config change) |
| RAG top-K reduction (10→3) | 5% input tokens | Low (config change) |
| Output token limit | 15% output tokens | Low (max_tokens param) |
| **Total** | **~30% reduction** | **~2 days** |

### Medium-Term (v1.2)

| Technique | Expected Savings | Effort |
|---|---|---|
| Cache-aware prompt construction | 40% of RCA calls hit cache | Medium |
| Multi-turn summarization | 50% tokens in long conversations | Medium |
| Fine-tuned small model for routing | Bypass reasoning model for simple queries | High |

## 7. Measurement

```bash
# Token cost per factory per day
SELECT 
  factory_id,
  DATE(timestamp) as day,
  model,
  SUM(input_tokens) as input_tokens,
  SUM(output_tokens) as output_tokens,
  SUM(cost_usd) as cost
FROM token_usage
GROUP BY factory_id, DATE(timestamp), model
ORDER BY day DESC;

# Cache hit rate
redis-cli INFO stats | grep keyspace_hits
redis-cli INFO stats | grep keyspace_misses
```

## 8. Optimization Scorecard

| Dimension | Current | Target | Status |
|---|---|---|---|
| RCA prompt tokens | 1200 | ≤800 | — |
| Copilot prompt tokens | 600 | ≤400 | — |
| RCA cache hit rate | 0% | 40% | — |
| RAG cache hit rate | 0% | 80% | — |
| MES cache hit rate | 0% | 60% | — |
| Vector recall@10 | — | >95% | — |
| Neo4j page cache hit | — | >90% | — |
| Monthly token cost (500 users) | $12,600 | ≤$9,000 | — |
