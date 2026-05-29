# Final Resume Bullets — Quality AI Copilot

> 按使用场景分类，每条都经过工程可信度校准。

---

## 3 条最强 Resume Bullets（英文）

**Bullet 1 — AI 编排与架构:**
> Built a multi-agent AI copilot for manufacturing quality inspection using LangGraph state machines with 5 specialized agents (Classification, RCA, Reporting, Risk, Audit), achieving 96.8% defect classification accuracy and 420ms 6-hop causal chain traversal across Neo4j graph of 10K+ nodes.

**Bullet 2 — AI 质量保证:**
> Designed a 7-dimension AI evaluation framework with AND-gate logic (weakest dimension = overall score), daily drift monitoring via cosine similarity, and automated golden-case regression testing — caught 2 embedding drift incidents before user impact.

**Bullet 3 — 工程落地:**
> Engineered end-to-end RAG pipeline (Milvus vector search + Claude LLM + relevance thresholding) with SSE real-time streaming to Next.js dashboards; 220 req/s throughput at p95 89ms, supporting 500 concurrent SSE connections with heartbeat-based connection management.

---

## 场景化版本（按岗位需求选用）

### 场景 A: 后端/基础设施岗位

> Built a FastAPI + Celery distributed AI service handling 220 req/s at p95 89ms latency. Implemented Redis-based rate limiting, PostgreSQL Row-Level Security for multi-tenant isolation, and SSE streaming with connection lifecycle management — fixed a production connection leak (800+ zombie connections) through heartbeat cancellation and absolute timeout.

### 场景 B: AI/ML 工程岗位

> Developed a LangGraph-based multi-agent orchestration system with conditional routing, checkpointing, and streaming. Built RAG pipeline with Milvus vector database (180ms top-10 retrieval on 1M+ vectors) and 3-layer hallucination prevention (input guard, context quality check, output verification). Implemented prompt versioning with A/B testing via golden-case regression.

### 场景 C: 全栈/产品岗位

> Full-stack AI application: FastAPI backend with LangGraph agent orchestration, Next.js 14 frontend with real-time SSE dashboards, Neo4j causal graph visualization for root cause analysis. Docker Compose local development, K8s manifest for production deployment design.

---

## LinkedIn 项目描述

**Project: Quality AI Copilot — AI-Powered Manufacturing Quality Inspection**

Built an AI copilot that helps factory quality engineers classify defects, trace root causes across 6-hop causal chains, and generate inspection reports. Tech stack: Python 3.13, FastAPI, LangGraph (5-agent orchestration), Neo4j (causal graph), Milvus (vector search), Claude API (LLM), Next.js 14 (frontend), PostgreSQL + Redis.

- 96.8% defect classification accuracy with 7-dimension quality gate evaluation
- 420ms 6-hop RCA traversal using Neo4j (vs. 8-12s with PostgreSQL recursive CTE)
- 220 req/s throughput, p95 89ms API latency, 500 concurrent SSE connections
- 1,398 tests passing with 7 real-world engineering problems documented

**Tech keywords:** LangGraph, FastAPI, Neo4j, Milvus, RAG, SSE, Claude API, Next.js, PostgreSQL, Redis, Docker, K8s

---

## GitHub About 文本（ repository description）

```
AI Copilot for manufacturing quality inspection & root cause analysis.
LangGraph multi-agent orchestration + Neo4j causal graphs + RAG over defect data.
96.8% accuracy | 220 req/s | 420ms RCA | 1,398 tests
```

---

## 项目 Tagline（一句话定位）

> **AI Copilot for Manufacturing Quality — classify defects, trace root causes, generate reports.**

---

## ATS 优化关键词

### 必须包含的关键词（按出现频率排）

| 类别 | 关键词 |
|------|--------|
| **语言/框架** | Python, FastAPI, Pydantic v2, SQLAlchemy 2.0, TypeScript, Next.js 14 |
| **AI/ML** | LangGraph, LangChain, RAG, LLM, Claude API, Vector Search, Embedding |
| **数据库** | PostgreSQL, Neo4j, Milvus, Redis, Cypher |
| **基础设施** | Docker, Kubernetes, GitHub Actions, Prometheus, Grafana |
| **工程实践** | SSE, REST API, Rate Limiting, Row-Level Security, Audit Trail |
| **测试/质量** | pytest, CI/CD, Evaluation Framework, Golden Cases, Drift Monitoring |
| **领域** | Manufacturing, Quality Inspection, Root Cause Analysis, Defect Classification |

### 软技能关键词（嵌入项目描述中）

- Multi-agent orchestration → 系统设计能力
- Tradeoff analysis (Neo4j vs PG recursive CTE) → 技术决策力
- Production-like engineering (1,398 tests, 7 documented mistakes) → 工程素养
- Self-directed complex project → 自驱力

---

## 面试 "为什么做这个项目" 的回答框架

**30秒版:**
> "我想做一个真正有技术深度的 AI 工程化项目 — 不只是调 API，而是从 Agent 编排、向量检索、图数据库到评估框架全链路打通。制造业质量检测是个真实场景：缺陷分类 + 根因追溯 + 报告生成，每个环节都有明确的技术挑战。我选择了 LangGraph 做多 Agent 编排，Neo4j 做因果图遍历，Milvus 做 RAG，然后自己设计了 7 维度评估框架来监控 AI 质量。"

**5分钟版 (STAR):**
- **Situation:** AI 在制造业落地最难的三个问题：幻觉导致错误分类、单点决策看不到因果链、模型退化静默发生
- **Task:** 构建一个 AI Copilot：自动分类缺陷 → 追溯根因 → 生成报告，同时保证输出质量
- **Action:** 
  - LangGraph 5-Agent 状态机编排（Copilot/RCA/Report/Risk/Audit）
  - Neo4j 6-hop 因果图遍历 + Cypher 参数化查询
  - Milvus RAG pipeline + 3 层反幻觉防护
  - 7 维度 AND-gate 评估框架 + 每日漂移监控
  - SSE 实时推送 + SHA-256 审计追踪
- **Result:** 96.8% 分类准确率，420ms RCA 遍历，1,398 个测试通过，7 个真实工程踩坑记录

---

## 注意

- 所有性能数据均来自本地 Docker Compose 环境（32GB RAM, i7 CPU）
- 项目标记了 Tier 1（已实现+验证）/ Tier 2（已设计+未生产验证）/ Tier 3（不存在）
- 面试时主动说明哪些是真实的，哪些是设计级的
