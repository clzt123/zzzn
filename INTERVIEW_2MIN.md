# Interview Pitches — Quality AI Copilot

> **适用于：AI 应用工程师（2 年经验）面试场景**

---

## 30 秒电梯版

"I built an AI Copilot for factory quality engineers. When a manufacturing defect appears, instead of spending 2-4 hours manually tracing the root cause across machine logs, material records, and process data, the Copilot does it in under 2 minutes. It uses five AI agents orchestrated by LangGraph, a Neo4j knowledge graph for causal analysis, and RAG over historical defect data. I also built an evaluation framework that monitors AI quality across 7 dimensions daily. All core components are functional via Docker Compose, with 1,400+ tests passing."

---

## 2 分钟项目介绍

### 背景 (20s)

"Manufacturing quality engineers spend 30-40% of their time just collecting data from different systems — MES, SCADA, ERP, SharePoint — before they can even start analyzing a defect. Then root cause analysis takes another 2-4 hours per defect, relying heavily on senior engineers' experience."

### 我做了什么 (50s)

"I built an AI Copilot that automates this workflow. Five specialized agents work together through LangGraph state machines:

- A classification agent identifies the defect type and assigns a confidence score
- An RCA agent traverses a Neo4j causal graph 6 hops deep to find the root cause
- A knowledge retrieval agent does semantic search over historical defects using Milvus vector search
- A report agent generates structured quality reports
- A risk agent predicts potential defects 48 hours ahead based on historical patterns

The system pushes real-time results to dashboards via SSE, and all critical AI decisions go through a human-in-the-loop approval gate with cryptographic audit hashes."

### 工程深度 (30s)

"The part I'm most proud of is the evaluation framework — 7 dimensions checked daily with drift monitoring. I caught two embedding degradation incidents before they affected accuracy. I also ran into some real engineering problems: LangGraph state explosion where state dicts grew to 50K+ tokens, SSE connection leaks that accumulated 800+ zombie connections, and Neo4j query performance cliffs from supernodes. Each one taught me something documentation wouldn't have."

### 诚实边界 (20s)

"This is a personal project — all core AI components work via Docker Compose, with 1,400+ tests passing. The Kubernetes manifests and CI/CD pipeline are designed but not deployed to a cloud environment. I focused on AI engineering depth, not DevOps breadth."

---

## 5 分钟技术版

### 架构决策 (90s)

"Let me walk through the three most important technical decisions:

**First, LangGraph over simple if/else.** The Copilot has conditional branching based on confidence scores — above 90% goes straight to the result, 70-90% gets RAG enrichment, below 70% escalates to human review. I needed state to flow across nodes, checkpointing for failure recovery, and conditional routing. LangGraph's StateGraph + conditional edges maps directly to this. I tried a hand-rolled state machine first — it worked until I needed to add a fourth agent, then the edge cases exploded.

**Second, Neo4j over PostgreSQL recursive CTE for RCA.** The causal analysis traverses defects → machines → processes → materials → environment — 6 hops across 5 node types. On a synthetic graph with 50K+ nodes, PostgreSQL recursive CTE degraded to 8-12 seconds. Neo4j's index-free adjacency does it in 420ms. The tradeoff is operational complexity — now I have two databases to manage. But when an engineer is waiting for an answer, 420ms vs 8 seconds determines whether they use the tool.

**Third, SSE over WebSocket for real-time updates.** Quality dashboards are unidirectional — server pushes to browser, browser never pushes back. SSE works through standard HTTP/2 proxies without protocol upgrades. The browser EventSource API handles reconnection automatically. WebSocket would add bidirectional capability we don't need plus sticky session requirements on the load balancer."

### 踩坑经历 (60s)

"I ran into seven real engineering problems that shaped how I think about AI systems:

The biggest one was LangGraph state explosion. Early on I stored full RAG context in the state dict — 10 documents × 2,000 tokens each × 7 nodes. The state grew to 50K+ tokens, checkpoint serialization took 3+ seconds, and checkpoint files hit 40MB on disk. I fixed it by storing document references instead of full text — reduced state size by 90%. The lesson: LangGraph state should be treated like a database row, not a cache.

Another was embedding drift. Over 3 weeks, classification accuracy dropped from 96.8% to 91.2%. Nobody noticed until a hypothetical quality engineer would have complained. I now run daily cosine similarity checks between query embeddings and retrieved document embeddings, with an automatic index rebuild trigger below 0.85 similarity."

### 评估框架 (60s)

"The evaluation framework checks AI output across 7 dimensions daily: accuracy, latency, safety, relevance, consistency, completeness, and governance. I originally used weighted averages, but that masked a safety failure — we scored 95% overall while safety was at 62%. Now we use AND logic: if any dimension fails, the overall gate fails. Safety can't be averaged away."

### 诚实边界 (30s)

"Everything I described runs via Docker Compose. The Kubernetes manifests exist but haven't been deployed to EKS. My time allocation was roughly 70% AI engineering, 20% testing, and 10% infrastructure design. I know where my depth is, and I'm upfront about where it isn't."

---

## 人设表达指南

### 语气定位

- **不是** "全栈专家" — 是"AI 应用工程师，后端偏重"
- **不是** "架构师" — 是"独立实现者，能做技术决策"
- **不是** "研究者" — 是"工程师，关注能跑的东西"

### 常用表达

| 用这个 | 不要用这个 |
|--------|-----------|
| "I built" / "I implemented" | "We designed" / "The platform" |
| "Here's what I learned" | "The system achieves" |
| "I chose X because Y" | "Best practice is X" |
| "This runs via Docker Compose" | "This is production-ready" |
| "I focused on AI engineering depth" | "I'm a full-stack engineer" |
| "Let me show you" | "Trust me" |

### 禁止词汇

- AGI, superintelligent, autonomous civilization
- planetary, sovereign, hyperscale, worldwide
- self-evolving, self-healing ecosystem
- enterprise platform vision, digital transformation
- next-generation, cutting-edge, state-of-the-art

### 鼓励词汇

- built, implemented, tested, verified
- runs, works, passes
- chose, decided, rejected
- learned, fixed, caught
- specific numbers (420ms, 96.8%, 500 concurrent)
