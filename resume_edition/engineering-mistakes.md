# Engineering Mistakes — Real Problems Encountered

> These are real issues I ran into while building this project. Each one taught me something that "just reading the docs" wouldn't have.

---

## 1. LangGraph State Explosion

**Problem:** Early versions of the Copilot agent stored the full RAG context (10+ documents × 2000 tokens each) in the LangGraph state dict. As the graph progressed through 5-7 nodes, each node added more data. The state dict grew to 50K+ tokens, making checkpoint serialization slow (3+ seconds) and causing memory pressure.

**Symptoms:** Copilot latency spiked from 1.2s to 8s after running for a few hours. Checkpoint files on disk were 40MB+ each.

**How I found it:** Added `sys.getsizeof(state)` logging at each graph node. Saw state size growing linearly with node count.

**Fix:** Changed RAG context to a reference (document IDs + collection name) instead of storing full text. LLM node fetches full text when needed. Reduced state size by 90%.

**Lesson:** LangGraph state should store pointers, not payloads. The state is serialized at every checkpoint — treat it like a database row, not a cache.

---

## 2. SSE Connection Leak

**Problem:** SSE connections would accumulate over hours. After running overnight, the server had 800+ "active" connections but only 200 actual clients. Memory usage grew until OOM.

**Symptoms:** Grafana showed `active_sse_connections` monotonically increasing. Server restarted every 12 hours.

**How I found it:** Added client IP + connection timestamp logging. Found connections from clients that had disconnected hours ago but weren't cleaned up.

**Root cause:** Two issues: (1) `asyncio.create_task()` for heartbeat was never cancelled when client disconnected. (2) The `request.is_disconnected` check happened only once every 30 seconds, so connections lived at least 30 seconds after disconnect.

**Fix:** (1) Wrapped heartbeat in `asyncio.wait_for()` with cancellation on disconnect. (2) Reduced disconnect check interval to 2 seconds. (3) Added 5-minute absolute timeout — any connection older than 5 minutes gets force-closed (clients re-establish automatically via EventSource).

**Lesson:** Long-lived connections need defense in depth. Grace period, timeout, cancellation, monitoring — not just one mechanism.

---

## 3. Neo4j Query Performance Cliff

**Problem:** RCA 6-hop traversal worked fine in development (420ms) but degraded to 8+ seconds in staging with real data volume.

**Symptoms:** Only happened intermittently. Some RCA queries fast, some slow. No obvious pattern.

**How I found it:** Added `PROFILE` to slow Cypher queries. Discovered that queries touching certain machine nodes went through a supernode — a machine that had 50,000+ relationships, causing Cartesian product explosion.

**Root cause:** The Cypher query used `MATCH path = (d:Defect)-[*1..6]->(r:RootCause)` without relationship type filtering. The supernode (a high-volume CNC machine) connected to tens of thousands of defects, parts, and processes, making the path enumeration blow up.

**Fix:** (1) Added relationship type filters: `-[:CAUSED_BY|AFFECTS|PRECEDES*1..6]->`. (2) Added an intermediate node label to partition the graph. (3) Set a hard 2-second query timeout with fallback to 4-hop analysis.

**Lesson:** Graph queries that work on small data can catastrophically fail on real data. Always test with a "supernode" scenario. Always have a timeout.

---

## 4. Embedding Drift (Silent Degradation)

**Problem:** Over 3 weeks, the Copilot's classification accuracy dropped from 96.8% to 91.2%. No code changes. No model changes. No one noticed until a quality engineer complained that "the AI keeps getting the surface finish defects wrong."

**Symptoms:** Gradual accuracy decline, not a sudden drop. Early warning signs were there but not monitored.

**How I found it:** Daily evaluation runs showed relevance scores dropping from 0.91 to 0.84 over the same period. The RAG context was slowly becoming less relevant to the queries.

**Root cause:** New defect types were introduced for a new product line. These defects had different characteristics (measurement ranges, terminology) than the historical data the embeddings were trained on. The embedding model (text-embedding-3-large) was the same, but the data distribution had shifted.

**Fix:** (1) Added daily cosine similarity monitoring between query embeddings and retrieved doc embeddings. (2) Added an automated index rebuild trigger when average cosine similarity drops below 0.85. (3) Added a scheduled weekly re-embedding of the full defect corpus.

**Lesson:** AI degradation is usually gradual, not sudden. Without daily evaluation, you discover it from users, not from monitoring. That's too late.

---

## 5. Prompt Version Chaos

**Problem:** Early on, I edited prompt templates directly in the YAML files without version tracking. When an updated prompt performed worse in production, I couldn't roll back because I didn't know which version was previous.

**Symptoms:** "The Copilot was better last week" — but no one could prove it or restore the old behavior.

**How I found it:** Operator feedback. The new prompt was producing verbose, overly cautious classifications that slowed down the quality review process.

**Root cause:** No prompt versioning. YAML files were edited in-place. No A/B comparison before deployment. No rollback mechanism.

**Fix:** (1) Prompt file naming convention: `copilot_classify_v2.3.yaml`. (2) Golden cases (500 labeled examples) run against every new prompt version before deployment. (3) New prompts must outperform current on 3 consecutive days of evaluation before promotion. (4) Old prompt files are archived, not deleted.

**Lesson:** Prompts are code. They need versioning, testing, and rollback just like any other code change.

---

## 6. Multi-Tenant Data Leak Risk

**Problem:** During code review, I realized the PostgreSQL row-level security policy was applied to the `quality_inspections` table but NOT to the `audit_logs` table. An audit query from tenant A could potentially see tenant B's audit entries.

**Symptoms:** Never hit production. Caught during a security review prompted by the evaluation framework's "governance" dimension check.

**How I found it:** Wrote a test: `test_tenant_isolation_audit_logs()` that created records for two tenants and verified queries from one tenant couldn't see the other's data. The test failed on `audit_logs`.

**Root cause:** I added RLS to the "obvious" tables (inspections, reports, users) but forgot about auxiliary tables created later (audit_logs, prompt_cache, evaluation_results).

**Fix:** (1) Applied RLS to all tables with tenant data. (2) Wrote a parameterized test that iterates over ALL table models and verifies RLS is active. (3) Added a migration lint rule: any new table with a `tenant_id` column MUST have RLS.

**Lesson:** Security policies that rely on "remembering to apply them" will miss things. Automate the check. Test every table, not just the obvious ones.

---

## 7. Evaluation Metric Design Mistake

**Problem:** The original evaluation framework used a weighted average of all 7 dimensions to compute the "overall score." This masked failures: a model could score 95% overall while completely failing the safety dimension (which was only 15% weight).

**Symptoms:** The dashboard showed "PASS — 95%" but the safety dimension had dropped to 62% (below the 100% threshold). The weighted average hid this.

**How I found it:** During a demo preparation, I happened to look at the per-dimension breakdown and noticed safety was failing while overall showed green.

**Root cause:** Weighted average is the wrong aggregation for quality gates. Quality gates should be AND logic (all must pass), not OR logic (some failures are okay if others are good).

**Fix:** Changed from weighted average to "all gates must pass." If any dimension fails its threshold, the overall gate is FAIL. The overall score is now `min(all_dimension_scores)` — the weakest dimension IS the overall score.

**Lesson:** Safety and governance dimensions should never be averaged away. A car with failed brakes but excellent fuel economy doesn't "average out" to a good car.

---

## Summary: What These Mistakes Have In Common

| Theme | Example |
|-------|---------|
| **Default behavior isn't safe** | Multi-tenant RLS, SSE connection timeout |
| **Test at scale, not just dev** | Neo4j supernode, LangGraph state size |
| **Monitor trends, not snapshots** | Embedding drift, prompt degradation |
| **Automate checks, not memory** | RLS per-table, prompt versioning |
| **AND gates, not averages** | Evaluation scoring, quality gates |

These mistakes are what separate "I built an AI app" from "I engineered an AI system." The system-level thinking — anticipating failure modes, automating safeguards, monitoring degradation — is what interviewers look for in experienced candidates.
