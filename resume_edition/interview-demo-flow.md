# Interview Demo Flow — 20 Minute Walkthrough

## Setup (Before Interview)

- [ ] `docker compose up -d` (all services healthy)
- [ ] Frontend running at `localhost:3000`
- [ ] Have sample inspection data ready in clipboard
- [ ] Browser tabs: Dashboard, Copilot Chat, Grafana
- [ ] VS Code open to `orchestrators/copilot/graph.py`

---

## Minute 0-2: Architecture Overview

**Show:** Whiteboard or draw.io diagram (or just talk through the README architecture section)

**Key points:**
- "5 AI agents orchestrated by LangGraph state machines"
- "Each agent has a specific job: detect, trace, report, predict, audit"
- "RAG pipeline: Milvus vector search over historical defects → Claude generates analysis"
- "Neo4j causal graph for root cause tracing"

**Interviewer might ask:** "Why 5 agents instead of one?"
**Answer:** "Separation of concerns. Each agent has a narrow, testable responsibility. Copilot detects, RCA traces, Report formats. If we need to improve RCA without touching classification, we can."

---

## Minute 2-5: Live Copilot Demo

**Show:** Copilot Chat UI

**Action:**
1. Type: "Analyze this inspection: Surface roughness Ra 0.82 on PN-2026-05421 at CNC-LATHE-03"
2. Show the Copilot agent running (LangGraph steps visible if possible)
3. Point out: classification result, confidence score, RAG context used

**Key points:**
- "The Copilot validates the input, classifies the defect, then enriches with RAG"
- "Confidence 94.7% — above threshold, so no human review needed"
- "If confidence were below 80%, it would auto-escalate"

**Interviewer might ask:** "How do you know the RAG context is relevant?"
**Answer:** "We measure relevance score (cosine similarity between query and retrieved docs). Threshold is 0.85. Below that, we tell the LLM 'I don't have relevant context' rather than letting it hallucinate."

---

## Minute 5-9: RCA Deep Dive

**Show:** RCA results page or Neo4j Browser (if installed)

**Action:**
1. Click "Run RCA" on the detected defect
2. Walk through the causal chain: Defect → Machine #3 → Tool Wear → Maintenance Gap
3. Show the evidence for each hop

**Key points:**
- "The RCA Agent traverses a Neo4j causal graph — 6 hops max"
- "Each hop has evidence: machine parameters, maintenance records, material batch data"
- "SHA-256 hash on every node for audit"

**Interviewer might ask:** "Why Neo4j instead of SQL joins?"
**Answer:** "Recursive CTE on PostgreSQL degrades past 4 hops. Neo4j's index-free adjacency gives us 420ms for 6-hop traversal. Also, the causal graph schema changes frequently — Neo4j handles that without migrations."

---

## Minute 9-12: Evaluation & Governance

**Show:** Evaluation dashboard tab or explain the concept

**Action:**
1. Show the 7-dimension quality gate results (or explain them)
2. Walk through one dimension in detail (e.g., Relevance: how we measure it)
3. Show governance: agent boundary enforcement, audit trail

**Key points:**
- "7 dimensions checked daily: accuracy, latency, safety, relevance, consistency, completeness, governance"
- "Drift monitoring catches degradation before users notice"
- "Human-in-the-loop: critical decisions require operator approval"

**Interviewer might ask:** "Isn't 7 dimensions overkill?"
**Answer:** "Accuracy alone is misleading. A model can be 95% accurate but producing unsafe recommendations 1% of the time. Or accurate but slow. Multi-dimensional evaluation tells us WHAT degraded, not just THAT something degraded."

---

## Minute 12-15: SSE & Real-Time Architecture

**Show:** Live dashboard with SSE connection

**Action:**
1. Open DevTools → Network → EventSource tab
2. Show the SSE stream with live inspection data
3. Submit a new inspection and show it appearing in real-time

**Key points:**
- "SSE gives us server→client push without WebSocket complexity"
- "Automatic reconnection built into the browser EventSource API"
- "500 concurrent connections at <15ms first-byte latency"

**Interviewer might ask:** "Why SSE instead of WebSocket?"
**Answer:** "Unidirectional dashboard doesn't need bidirectional communication. SSE is simpler: no protocol upgrade, no sticky sessions, works through standard HTTP proxies. For chat input, we use regular HTTP POST."

---

## Minute 15-18: Monitoring & Operations

**Show:** Grafana dashboard (or describe what it would show)

**Action:**
1. Show the main Grafana dashboard with latency/throughput/error rate panels
2. Show AI-specific metrics: confidence distribution, agent step count, RAG relevance trend
3. Mention self-healing: auto-restart on error rate spike

**Key points:**
- "Prometheus collects metrics at every layer: API, orchestrator, LLM call, DB query"
- "Grafana panels give us a single pane of glass for system health"
- "OpenTelemetry spans for full request tracing"

**Interviewer might ask:** "What's the most important metric?"
**Answer:** "AI confidence distribution over time. If the distribution shifts — more low-confidence outputs — something is wrong: maybe embedding drift, maybe a new defect type, maybe model behavior changed. Everything else (latency, error rate) is standard web app monitoring."

---

## Minute 18-20: Q&A + Key Takeaways

**Prepare to answer:**
- "What was the hardest part?" → "LangGraph state machine debugging. Conditional edges make execution paths hard to trace."
- "What would you do differently?" → "Async LangGraph from the start. We're sync inside Celery workers."
- "Is this production-ready?" → "It's engineered for production with evaluation and monitoring, but real factory deployment would need hardening, security audit, and operator training."

**Leave them with:**
- Clean architecture, clear separation of concerns
- AI engineering depth beyond "I called the Claude API"
- Understanding that you know the TRADEOFFS, not just the tools

---

## Emergency Backup (If Demo Fails)

If anything doesn't work live, pivot to code walkthrough:
1. Open `orchestrators/copilot/graph.py` — walk through the LangGraph state machine
2. Open `services/rag_service.py` — show the RAG pipeline code
3. Open `evaluation/quality_gates/` — explain the evaluation framework structure
4. Open `repositories/neo4j_repository.py` — show parameterized Cypher queries

**Code is more reliable than a live demo.** If the demo works, it's a bonus. If it doesn't, explain what SHOULD happen while showing the code that makes it happen.
