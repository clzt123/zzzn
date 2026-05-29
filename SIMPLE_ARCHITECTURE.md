# Simple Architecture — 5 Decisions Explained Clearly

> **用"2 年工程师能讲清楚"的方式解释每个关键技术选择。**

---

## 1. Why LangGraph?

**Problem:** The Copilot needs to route defects through different paths based on AI confidence scores. High confidence → direct result. Medium → enrich with RAG. Low → escalate to human. This isn't a linear pipeline — it's a state machine with conditional branching.

**Solution:** LangGraph `StateGraph` + `conditional_edges`. Define 4 nodes (validate → classify → enrich → decide), add conditional routing from the classify node based on `state["confidence"]`. State flows across nodes automatically, and checkpointing gives free failure recovery.

**Tradeoff:** LangGraph is lower-level than AutoGen. More boilerplate to write, no built-in "agent conversation" pattern. Had to build the agent communication protocol from scratch.

**Mistake:** LangGraph state explosion. Stored full RAG documents (10 docs × 2,000 tokens) in state → 50K+ tokens → 3+ second checkpoint serialization. Fix: store document IDs + collection name as references, fetch full text only when needed. State size down 90%.

---

## 2. Why Neo4j + PostgreSQL + Milvus?

**Problem:** Three fundamentally different query patterns. (1) "Get inspection record #1234" — standard CRUD. (2) "Trace this defect through 6 hops to find root cause" — graph traversal. (3) "Find the 10 most similar historical defects to this description" — vector similarity search.

**Solution:** Each query pattern gets the right database. PostgreSQL for structured records (inspections, users, audit logs). Neo4j for causal graph traversal (Defect → Machine → Process → Material → RootCause). Milvus for semantic search (1M+ 1536-dim vectors, 180ms top-10).

**Tradeoff:** Three databases = three connection pools, three backup strategies, three things to monitor. For small data (<100K records, <4 hop queries), PG-only with pgvector would be simpler.

**Mistake:** Neo4j supernode. A synthetic machine node with 50K+ relationships caused 6-hop queries to degrade from 420ms to 8+ seconds — Cartesian product explosion. Fix: added relationship type filters (`-[:CAUSED_BY|AFFECTS*1..6]->`) and a hard 2-second query timeout.

---

## 3. Why an Evaluation Framework?

**Problem:** AI systems don't fail with a crash — they degrade silently. Embedding drift makes RAG less relevant over weeks. Prompt changes alter output format. Model updates shift confidence calibration. Monitoring only accuracy misses all of this.

**Solution:** 7-dimension evaluation run daily: accuracy, latency, safety, relevance, consistency, completeness, governance. Each dimension has a baseline from golden cases and a threshold. Drift monitoring tracks trends — not just point-in-time checks.

**Tradeoff:** Maintaining 7 dimensions requires golden cases datasets, daily evaluation runs, threshold tuning, and alert management. More operational work than a single accuracy metric.

**Mistake:** Weighted average masked failures. A model scored 95% overall while safety was at 62% (below the 100% threshold). Fix: changed from weighted average to AND logic — the weakest dimension IS the overall score. Safety can't be "averaged away."

---

## 4. Why SSE?

**Problem:** Quality dashboards need live updates when new inspections arrive. The data flow is server→browser only — the browser never needs to push data back over the same connection.

**Solution:** Server-Sent Events. Browser `EventSource` API handles reconnection automatically with `Last-Event-ID` for catch-up. Works through standard HTTP/2 proxies without protocol upgrades. No sticky sessions needed on the load balancer.

**Tradeoff:** SSE can't send client→server messages over the same connection. Chat input uses regular HTTP POST. Chrome limits SSE to 6 connections per domain — multiplex multiple streams into one.

**Mistake:** Connection leak. After running overnight, 800+ zombie connections accumulated because heartbeat `asyncio.create_task()` was never cancelled on disconnect. Fix: three-layer defense — heartbeat wrapped in `asyncio.wait_for()` with cancellation, disconnect check every 2 seconds (was 30), and 5-minute absolute timeout with automatic client reconnection.

---

## 5. Why Human-in-the-Loop?

**Problem:** AI classification of manufacturing defects has asymmetric consequences. A false positive (flagging a good part as defective) costs a re-inspection. A false negative (missing a real defect) means a defective product reaches the customer — much worse.

**Solution:** Configurable confidence thresholds route low-confidence decisions to human review. A governance layer enforces agent boundaries (Agent A can't modify Agent B's decision). Every AI output has a SHA-256 hash for audit trail.

**Tradeoff:** HITL adds latency (~50ms per governance check) and means some decisions wait for human availability. The 3% escalation rate (decisions below confidence threshold) is acceptable for manufacturing where mistakes are expensive.

**Mistake:** RLS gap. Row-level security was applied to `quality_inspections` but forgotten on `audit_logs` — a tenant query could potentially see another tenant's audit data. Fix: parameterized test that iterates over ALL table models and verifies RLS is active. Security policies that rely on memory will miss things.
