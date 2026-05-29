# Engineering Tradeoffs — Why These Choices?

Each section covers: **What we chose → What we rejected → Why → What we sacrificed**

---

## 1. Neo4j vs PostgreSQL Recursive CTE for RCA

### Chose: Neo4j
**Why:** RCA causal chain traversal (Defect → Machine → Process → Material → RootCause) is a graph problem. Neo4j's native graph storage and index-free adjacency make 6-hop traversals fast (420ms). The schema evolves frequently as new causal relationships are discovered — graph databases handle this without migrations.

**Rejected:** PostgreSQL recursive CTE, or storing graph edges in a relational table with self-joins.

**Tradeoff accepted:** Neo4j adds a second database to operate. Cypher has a learning curve. The team needs to understand graph modeling (nodes, relationships, labels) which is different from relational modeling.

**Why it's worth it:** A 6-hop recursive CTE on a relational table with 100K+ nodes degrades to 8-12 seconds. Neo4j does it in 420ms. For RCA, where engineers are waiting interactively, this latency difference determines usability.

---

## 2. SSE vs WebSocket for Real-Time Updates

### Chose: Server-Sent Events (SSE)
**Why:** Quality inspection dashboards need one-way data flow (server → browser). SSE is simpler: native browser `EventSource` API, automatic reconnection, works through HTTP/2 proxies without special configuration. No need for a WebSocket library or protocol upgrade handshake.

**Rejected:** WebSocket (bidirectional).

**Tradeoff accepted:** SSE can't send client → server messages over the same connection. For chat input, we use regular HTTP POST. SSE connection limit per browser (6 per domain in Chrome) means we multiplex multiple streams into one connection.

**Why it's worth it:** For a unidirectional dashboard, SSE eliminates protocol complexity. WebSocket would add bidirectional capability we don't need while requiring sticky sessions on the load balancer and a more complex reconnection strategy.

---

## 3. LangGraph vs AutoGen / CrewAI

### Chose: LangGraph
**Why:** LangGraph is a state machine framework, not an agent framework. This matters because our 5 agents have clear, predictable workflows (validate → classify → enrich → decide) with conditional branching based on confidence scores. LangGraph's `StateGraph` + `conditional_edges` maps directly to this mental model. Checkpointing gives us free state recovery.

**Rejected:** AutoGen (Microsoft) and CrewAI.

**Tradeoff accepted:** LangGraph is lower-level than AutoGen. We write more boilerplate for agent communication. There's no built-in "agent conversation" pattern — we built our own negotiation protocol on top.

**Why it's worth it:** AutoGen's conversation-based model assumes agents chat freely to resolve tasks. Our agents have a structured pipeline with governance constraints — free-form conversation would make audit and boundary enforcement harder. LangGraph's explicit state machine gives us control and predictability.

---

## 4. Three Databases (PostgreSQL + Neo4j + Milvus)

### Chose: Polyglot persistence
**Why:** Each database solves a fundamentally different query pattern:
- PostgreSQL: structured records, CRUD, transactions, RBAC
- Neo4j: graph traversal, causal chains, relationship-heavy queries
- Milvus: vector similarity search, semantic retrieval

**Rejected:** PostgreSQL-only (with pgvector for vectors, recursive CTE for graphs).

**Tradeoff accepted:** Three databases means three connection pools, three backup strategies, three monitoring dashboards, three sources of operational complexity.

**Why it's worth it:** PostgreSQL with pgvector works for small-scale vector search, but at 1M+ vectors, dedicated vector databases are 5-10x faster. PostgreSQL recursive CTE works for 2-3 hop traversal but degrades sharply beyond 4 hops. Each specialized database gives 5-50x performance improvement for its specific query pattern. For an interactive copilot where engineers wait for results, this matters.

---

## 5. Evaluation Framework vs Just Monitoring Accuracy

### Chose: 7-dimension evaluation with daily drift detection
**Why:** AI systems degrade in multiple dimensions simultaneously. Embedding drift makes RAG less relevant. Prompt drift changes output format. Model updates change confidence calibration. Monitoring only accuracy misses these.

**Rejected:** Simple accuracy tracking.

**Tradeoff accepted:** Maintaining 7 evaluation dimensions requires golden cases datasets, daily evaluation runs, drift threshold configuration, and alert management. It's more engineering effort than a single accuracy metric.

**Why it's worth it:** We caught 2 embedding drift incidents before users noticed. The relevance dimension (cosine similarity between retrieved context and expected context) detected that our Milvus index had degraded, triggering a rebuild. Without this, users would have experienced "the AI is getting dumber" without us knowing why.

---

## 6. RAG vs Fine-Tuning

### Chose: RAG (Retrieval-Augmented Generation)
**Why:** Factory defect patterns, SOPs, and FMEA documents change frequently. New products introduce new defect types. Fine-tuning would require retraining on every change. RAG decouples knowledge (in Milvus) from reasoning (in Claude).

**Rejected:** Fine-tuning a model on factory defect data.

**Tradeoff accepted:** RAG adds retrieval latency (~180ms for Milvus search) and context window management complexity. The LLM can only "see" what the retriever finds.

**Why it's worth it:** When a new product line launches with new defect types, we just add new documents to Milvus. Fine-tuning would require data collection, training runs, evaluation, and deployment — a multi-week cycle vs. instant update with RAG.

---

## 7. Constitutional AI Governance vs Simple Allow/Deny Lists

### Chose: Multi-agent constitutional governance with boundary enforcement
**Why:** With 5 agents operating on shared data, simple allow/deny lists can't handle agent-agent conflicts. The governance layer provides: agent boundary enforcement (Agent A can't modify Agent B's decisions), consistency verification (cross-agent output check), and cryptographic audit trail.

**Rejected:** Simple input/output filtering.

**Tradeoff accepted:** Governance adds latency (~50ms per check) and complexity. Each agent action goes through a validation pipeline.

**Why it's worth it:** For manufacturing quality, audit trail is non-negotiable. When a defect reaches the customer, the factory needs to trace every decision that led to it passing inspection. Cryptographic hashing + governance lineage provides this. Simple filters don't.

---

## Summary: The Pattern Behind These Choices

| Principle | Applied In |
|-----------|-----------|
| **Right tool for the query pattern** | Neo4j for graphs, Milvus for vectors, PG for records |
| **Simplicity when possible** | SSE over WebSocket (unidirectional is simpler) |
| **Control when necessary** | LangGraph over AutoGen (predictable > conversational) |
| **Prevention over cure** | Evaluation framework catches drift before users do |
| **Freshness over training** | RAG over fine-tuning (instant update > retraining cycle) |
| **Audit is a feature** | Governance layer provides traceability |
