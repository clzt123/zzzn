# Final Positioning — Resume & Career Alignment

## 项目一句话定位

> **Quality AI Copilot** — 面向制造业的企业级多 Agent AI 平台，使用 LangGraph 编排 5 个 AI Agent 实现实时缺陷检测、根因分析和风险预警。

---

## 适合的岗位方向

### 1. AI 应用工程师 (AI Application Engineer)
**匹配度: 95%**
- 核心技能匹配: FastAPI + LangGraph + RAG + LLM integration
- 项目完美展示: AI agent 设计、prompt 工程、评估框架
- 差异化: 多数候选人的 AI 项目是"调 API + 简单 prompt"，这个项目有完整的编排 + 治理 + 评估

### 2. AI Agent 工程师
**匹配度: 90%**
- 核心技能匹配: Multi-agent orchestration, LangGraph, tool integration
- 项目完美展示: 5-agent 协作、边界执行、协商协议、决策追溯
- 差异化: 不是简单的"ReAct agent"，而是带治理框架的多 agent 系统

### 3. AI Platform 工程师
**匹配度: 85%**
- 核心技能匹配: API 设计、模型服务化、评估 pipeline、监控
- 项目展示: 完整的 AI 基础设施（从 API 到评估到部署）
- 不足: 可能缺乏"大规模模型服务"经验（实话实说）

### 4. LLM Application Engineer
**匹配度: 95%**
- 核心技能匹配: RAG, prompt engineering, LLM orchestration, guardrails
- 项目完美展示: RAG pipeline + evaluation + hallucination control
- 差异化: 完整的 RAG 评估闭环（不是"接了个向量库"）

### 5. 智能制造 AI 工程师
**匹配度: 80%**
- 核心技能匹配: MES integration, quality analytics, RCA
- 项目展示: 工厂场景的 AI 应用
- 不足: 需要配合领域知识（制造/质量体系）

---

## 不适合的岗位

| 岗位 | 原因 |
|------|------|
| **分布式数据库专家** | 项目用了多个数据库但未做深度调优 |
| **Infra Architect** | 项目偏应用层，非基础设施深度 |
| **Foundation Model Researcher** | 项目是工程应用，非前沿 AI 研究 |
| **Compiler/Systems Engineer** | 完全不相关 |
| **纯前端工程师** | 前端是项目的一部分但非核心深度 |

---

## 简历中的建议写法

### 项目名称
**Quality AI Copilot Platform** | Personal Project | 2026

### 一句话定位
An enterprise AI copilot platform for manufacturing quality operations, featuring multi-agent LangGraph orchestration, RAG-powered defect analysis, and automated root cause investigation.

### 技术栈 (列举在简历侧边栏或技能区)
`Python` `FastAPI` `LangGraph` `Claude API` `Neo4j` `Milvus` `PostgreSQL` `Redis` `Next.js` `Docker` `K8s` `Prometheus` `Grafana`

### 核心亮点 (简历子弹点)
- Designed and implemented a **5-Agent LangGraph orchestration system** (Copilot, RCA, Report, Risk, Trace) with conditional routing and human-in-the-loop approval gates
- Built a **RAG pipeline** using Milvus vector database with continuous evaluation (7-dimension quality gate, daily drift monitoring, 96.8% classification accuracy)
- Implemented **real-time SSE streaming** (500+ concurrent connections, <15ms first-byte latency) for live quality inspection dashboards
- Designed **multi-tenant security architecture** with API key authentication, Redis sliding-window rate limiting, and PostgreSQL row-level security
- Achieved **1,280 unit tests** with 1,417 total tests, 7/7 quality gates passing, and comprehensive CI/CD pipeline

---

## 面试准备优先级

### 必须熟练 (会被深挖)
1. 5 个 LangGraph Agent 的工作流设计（画图解释）
2. RAG pipeline 的完整链路（embedding → retrieval → context → generation → evaluation）
3. Neo4j 因果图建模（为什么这样设计节点和关系）
4. Multi-tenant 安全设计（认证 → 授权 → 隔离 → 审计）
5. 评估框架的 7 个维度（每个维度的定义和阈值）

### 应该准备 (可能会问)
6. SSE vs WebSocket 的 tradeoff
7. Celery 任务队列的设计决策
8. 三个数据库的协同使用场景
9. CI/CD 流程
10. Self-healing 的具体场景

### 可以了解 (加分但不必须)
11. K8s 部署的基本概念
12. Prometheus 指标设计
13. TypeScript/Next.js 前端设计决策
14. 性能优化经验
15. 项目演进过程中的架构调整
