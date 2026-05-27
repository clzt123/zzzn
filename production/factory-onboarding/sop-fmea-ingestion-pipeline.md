# SOP / FMEA Knowledge Ingestion Pipeline

> Quality AI Copilot v1.0.0 | Knowledge Base Bootstrap & Incremental Update

## Overview

Each factory brings its own SOPs (Standard Operating Procedures), FMEA documents (Failure Mode and Effects Analysis), defect catalogs, and quality manuals. These must be ingested into the RAG vector store (Milvus) and the knowledge graph (Neo4j) before the factory goes live. After initial ingestion, the pipeline runs incrementally to capture updates.

**Data flow**: Raw Document → Chunking → Embedding → Milvus + Neo4j → Verification → Activation

## 1. Supported Document Formats

| Format | Parser | Handling |
|---|---|---|
| PDF (text) | PyMuPDF (fitz) | Extract text per page, preserve page numbers |
| PDF (scanned) | Tesseract OCR via `pytesseract` | GPU-accelerated if available; flagged for human review |
| DOCX | python-docx | Extract paragraphs + tables separately |
| XLSX | openpyxl | Convert each row to structured JSON; preserve column headers |
| Markdown | mistletoe | Parse headings as section boundaries |
| Plain text | Built-in | UTF-8 only; reject non-UTF-8 with error |
| Images (flowcharts) | Donut (Document Understanding Transformer) | Extract structured steps; low confidence → human review queue |

## 2. Chunking Strategy

### SOP Documents

```
Chunk size: 500 characters (configurable per factory)
Chunk overlap: 50 characters
Split on: heading boundaries (##, ###), then paragraph boundaries
Metadata preserved:
  - source_file: "SOP-A-0421-v3.pdf"
  - section: "3.2 Visual Inspection Procedure"
  - page: 12
  - doc_type: "SOP"
  - factory_id: "foxconn-shenzhen"
  - version: "3"
  - effective_date: "2025-11-01"
  - chunk_index: 14
```

### FMEA Documents

```
Chunk size: 300 characters (shorter — FMEA entries are dense)
Chunk overlap: 30 characters
Split on: failure mode boundaries (each row = one chunk)
Metadata preserved:
  - source_file: "FMEA-PCBA-2025Q4.xlsx"
  - process_step: "Reflow Soldering"
  - failure_mode: "Solder Bridge"
  - severity: 8
  - occurrence: 4
  - detection: 3
  - rpn: 96
  - doc_type: "FMEA"
  - factory_id: "foxconn-shenzhen"
  - chunk_index: 7
```

## 3. Ingestion Pipeline Stages

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│ Stage 1  │───▶│ Stage 2  │───▶│ Stage 3  │───▶│ Stage 4  │───▶│ Stage 5  │
│ Ingest   │    │ Parse    │    │ Embed    │    │ Store    │    │ Verify   │
└──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
     │               │               │               │               │
     ▼               ▼               ▼               ▼               ▼
  Upload to      Extract text    BGE-M3 →         Milvus insert   Recall@5 test
  S3/MinIO       + metadata      1024-dim vec     + Neo4j merge   per document
```

### Stage 1: Ingest

```bash
# Upload documents to factory-specific bucket
aws s3 cp ./factory-docs/ s3://quality-ai-knowledge/foxconn-shenzhen/documents/ \
  --recursive \
  --metadata "factory_id=foxconn-shenzhen,ingest_date=2026-05-27"

# Register in document registry (PostgreSQL)
curl -X POST http://api:8000/api/v1/knowledge/documents/register \
  -H "Content-Type: application/json" \
  -H "X-Factory-Id: foxconn-shenzhen" \
  -d '{
    "files": [
      {"path": "s3://quality-ai-knowledge/foxconn-shenzhen/documents/SOP-A-0421-v3.pdf", "doc_type": "SOP"},
      {"path": "s3://quality-ai-knowledge/foxconn-shenzhen/documents/FMEA-PCBA-2025Q4.xlsx", "doc_type": "FMEA"}
    ]
  }'
```

### Stage 2: Parse

```python
# Conceptual — actual implementation in knowledge/ingestion/parser.py
async def parse_document(doc: DocumentRecord) -> list[Chunk]:
    parser = PARSER_REGISTRY[doc.format]
    raw_text = await download_and_parse(doc.path, parser)
    chunks = CHUNKING_STRATEGIES[doc.doc_type].split(raw_text, doc.metadata)
    for chunk in chunks:
        chunk.metadata = {**doc.metadata, **chunk.metadata}
    return chunks
```

### Stage 3: Embed

```python
# Use existing BGE-M3 embedding service (localhost:8001)
# Batch size: 32 chunks per request (GPU memory optimized)
async def embed_chunks(chunks: list[Chunk]) -> list[ChunkWithVector]:
    texts = [chunk.text for chunk in chunks]
    response = await httpx.post(
        "http://embedding:8001/embed",
        json={"texts": texts, "model": "BGE-M3"},
        timeout=60.0
    )
    vectors = response.json()["embeddings"]
    return [
        ChunkWithVector(**chunk.dict(), vector=v)
        for chunk, v in zip(chunks, vectors)
    ]
```

### Stage 4: Store

**Milvus insert:**

```python
# Insert into factory-partitioned collection
from pymilvus import Collection

collection = Collection("knowledge_chunks")
collection.insert([
    [c.chunk_id for c in chunks],
    [c.vector for c in chunks],
    [c.text for c in chunks],
    [json.dumps(c.metadata) for c in chunks],
])
collection.flush()
```

**Neo4j merge (knowledge graph):**

```cypher
// For each FMEA entry: link failure mode → effect → cause → detection → SOP
MERGE (fm:FailureMode {code: $failure_mode_code, factory_id: $factory_id})
  ON CREATE SET fm.description = $description, fm.severity = $severity
MERGE (e:Effect {description: $effect, factory_id: $factory_id})
MERGE (c:Cause {description: $cause, factory_id: $factory_id})
MERGE (d:Detection {method: $detection_method, factory_id: $factory_id})
MERGE (sop:SOP {doc_id: $sop_reference, factory_id: $factory_id})
MERGE (fm)-[:HAS_EFFECT]->(e)
MERGE (c)-[:CAUSES]->(fm)
MERGE (d)-[:DETECTS]->(fm)
MERGE (sop)-[:MITIGATES]->(fm)
```

### Stage 5: Verify

```bash
# Recall test: for each ingested document, test top-5 retrieval
python scripts/verify_ingestion.py \
  --factory-id foxconn-shenzhen \
  --sample-size 20 \
  --min-recall-at-5 0.90

# Output:
# PASS: 20/20 documents meet recall@5 > 0.90
# WARN: SOP-A-0421-v3.pdf recall@5 = 0.72 (flagged for re-chunking)
```

## 4. Incremental Update Pipeline

Triggered by: S3 event notification on new/modified file in factory bucket.

```
S3 Event → SQS Queue → Knowledge Worker → Parse/Embed/Store/Verify (Stages 2-5)

Document versioning:
- Same file name + new version metadata → new chunks, old chunks marked superseded
- Old chunks retained for 30 days (rollback window)
- Vector IDs include version: {doc_id}_v{version}_chunk{idx}
```

## 5. Ingestion Performance Baseline

| Document Type | Avg Size | Parse Time | Embed Time | Total per Doc |
|---|---|---|---|---|
| SOP PDF (50 pages) | 2 MB | 3s | 8s (160 chunks) | ~12s |
| FMEA XLSX (200 rows) | 500 KB | 1s | 2s (200 rows) | ~4s |
| Quality Manual PDF (200 pages) | 8 MB | 12s | 30s (600 chunks) | ~45s |
| Scanned PDF with OCR (50 pages) | 5 MB | 60s | 8s | ~70s |

**Batch ingestion for new factory** (typical: 50 SOPs + 5 FMEAs + 2 manuals):
- Estimated: 57 documents, ~12,000 chunks
- Total time: ~15 minutes
- GPU memory peak: 4 GB (BGE-M3 fp16, batch size 32)

## 6. Error Handling & Retry

| Error | Retry Strategy | Max Retries | Dead Letter |
|---|---|---|---|
| S3 download timeout | Exponential backoff 5s→10s→20s | 3 | Move to `failed/` prefix |
| PDF parse error (corrupted) | None | 0 | Flag for manual review |
| OCR low confidence (<80%) | None | 0 | Route to human review queue |
| Embedding service unavailable | Exponential backoff 10s→30s→60s | 5 | Requeue to SQS with delay |
| Milvus insert failure | Exponential backoff 5s→10s→20s | 3 | Write to dead-letter collection |
| Neo4j merge conflict | Retry with fresh read | 2 | Log error, continue |

## 7. Knowledge Activation Gate

Before ingested knowledge goes live for a factory:

- [ ] **Coverage Check**: Every SOP section referenced by FMEA has a corresponding chunk
- [ ] **Recall Check**: Recall@5 > 90% on 20 random test queries
- [ ] **Hallucination Check**: 10 test RCA queries, 0 hallucination flags
- [ ] **Graph Connectivity**: No orphan nodes (FMEA failure mode without SOP link)
- [ ] **Factory QA Sign-off**: Factory QA lead reviews and approves knowledge base
- [ ] **Shadow Mode**: 1 day of shadow queries (results logged, not served)

## 8. Knowledge Retention & Cleanup

| Action | Trigger | Retention |
|---|---|---|
| Mark chunk superseded | New document version ingested | 30 days |
| Delete expired chunks | 30 days after superseded | Permanent |
| Archive document | Factory offboarded | 90 days, then permanent delete |
| Snapshot knowledge base | Before each factory go-live | 1 year |
