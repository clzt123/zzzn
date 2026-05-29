# Sample Queries & Scenarios

## API Queries

### 1. Submit Quality Inspection
```bash
curl -X POST http://localhost:8000/api/v1/inspections \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $API_KEY" \
  -d '{
    "part_id": "PN-2026-05421",
    "station": "CNC-LATHE-03",
    "measurements": {
      "surface_roughness_ra": 0.82,
      "diameter_mm": 25.01,
      "roundness_mm": 0.003
    },
    "operator_id": "OP-142"
  }'
```

### 2. Trigger RCA for a Defect
```bash
curl -X POST http://localhost:8000/api/v1/rca \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $API_KEY" \
  -d '{
    "defect_id": "DEF-20260528-0042",
    "max_hops": 6,
    "include_historical": true
  }'
```

### 3. Generate Quality Report
```bash
curl -X POST http://localhost:8000/api/v1/reports \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $API_KEY" \
  -d '{
    "date_range": {"start": "2026-05-01", "end": "2026-05-28"},
    "station_filter": ["CNC-LATHE-03", "CNC-MILL-07"],
    "format": "pdf"
  }'
```

### 4. SSE Stream (JavaScript)
```javascript
const es = new EventSource('http://localhost:8000/api/v1/inspections/stream');

es.addEventListener('defect_detected', (e) => {
  const defect = JSON.parse(e.data);
  console.log(`Defect: ${defect.classification} (${defect.confidence}%)`);
});

es.addEventListener('rca_complete', (e) => {
  const rca = JSON.parse(e.data);
  console.log(`Root cause: ${rca.root_cause}`);
});
```

## Cypher Queries (Neo4j)

### Find Causal Chain
```cypher
MATCH path = (d:Defect {id: "DEF-20260528-0042"})
             -[:CAUSED_BY*1..6]->(root:RootCause)
RETURN path, length(path) as hops
ORDER BY hops DESC
LIMIT 1
```

### Cross-Reference Similar Defects
```cypher
MATCH (d1:Defect {classification: "Surface Scratch"})
MATCH (d2:Defect {classification: "Surface Scratch"})
WHERE d1.id <> d2.id
  AND d1.station = d2.station
RETURN d1.id, d2.id, d1.timestamp, d2.timestamp
ORDER BY d1.timestamp DESC
LIMIT 20
```

## SQL Queries (PostgreSQL)

### Quality Trend by Station (Last 7 Days)
```sql
SELECT
  station,
  DATE(timestamp) as day,
  COUNT(*) as total_inspections,
  COUNT(*) FILTER (WHERE has_defect) as defect_count,
  ROUND(100.0 * COUNT(*) FILTER (WHERE has_defect) / COUNT(*), 2) as defect_rate_pct
FROM quality_inspections
WHERE timestamp >= NOW() - INTERVAL '7 days'
GROUP BY station, DATE(timestamp)
ORDER BY day DESC, defect_rate_pct DESC;
```

### Operator Performance Summary
```sql
SELECT
  operator_id,
  COUNT(*) as inspections,
  COUNT(*) FILTER (WHERE has_defect) as defects_found,
  AVG(confidence) as avg_confidence,
  COUNT(*) FILTER (WHERE overridden) as overrides
FROM quality_inspections
WHERE timestamp >= NOW() - INTERVAL '30 days'
GROUP BY operator_id
ORDER BY defects_found DESC;
```

## Milvus Vector Search

### Find Similar Defect Patterns
```python
from pymilvus import Collection

collection = Collection("defect_embeddings")
results = collection.search(
    data=[query_embedding],
    anns_field="embedding",
    param={"metric_type": "L2", "params": {"nprobe": 16}},
    limit=10,
    expr="station == 'CNC-LATHE-03'",
    output_fields=["defect_id", "classification", "timestamp"]
)
```

## Redis Caching Patterns

### Cache Recent RCA Results
```python
# Key: rca:{defect_id}  |  TTL: 3600s
rca_cache = redis.get(f"rca:{defect_id}")
if rca_cache:
    return json.loads(rca_cache)

# ... compute RCA ...
redis.setex(f"rca:{defect_id}", 3600, json.dumps(rca_result))
```

### Rate Limiting by API Key
```python
# Sliding window rate limiter
key = f"ratelimit:{api_key}:{datetime.utcnow().strftime('%Y%m%d%H%M')}"
count = redis.incr(key)
redis.expire(key, 60)
if count > 100:
    raise HTTPException(status_code=429)
```
