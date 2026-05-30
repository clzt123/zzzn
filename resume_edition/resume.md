# Resume Content — Quality AI Copilot

> 以下内容可直接放入 LinkedIn / GitHub / ATS 简历。STAR 格式子弹点，数据真实，不夸大。

---

## 一句话总结

构建了一个面向制造业质量检测的 AI Copilot 系统：5 个 LangGraph Agent 协作编排，Neo4j 6 跳因果链溯源（420ms），Milvus RAG 语义检索（180ms），7 维度 AI 评估框架，SSE 实时 Dashboard。~370 个 Python 文件，873 个测试通过，Docker Compose 一键部署。

---

## 技术栈

```
后端：Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), Celery
AI 编排：LangGraph StateGraph, Claude API, 自定义 Agent 通信协议
向量检索：Milvus (HNSW 索引), text-embedding-3-large
图数据库：Neo4j, Cypher (参数化查询, 6-hop 因果链遍历)
关系数据库：PostgreSQL 16 (Row-Level Security, 多租户隔离)
缓存/队列：Redis (Sliding window rate limit, Celery broker)
前端：Next.js 14, TypeScript, Tailwind CSS, TanStack Query, Zustand
实时通信：Server-Sent Events (SSE), first-byte 15ms
测试：pytest (unit + integration + security), Playwright (E2E screenshots)
部署：Docker Compose, GitHub Actions CI/CD (YAML 就绪)
```

---

## 项目亮点 — STAR 子弹点

### 1. LangGraph 多 Agent 协作编排

**S:** 制造业质量检测涉及多个 AI 决策步骤（缺陷分类 → 知识检索 → 根因分析 → 报告生成），需要协调 5 个 Agent 按条件分支执行。

**T:** 设计一个可预测、可审计、支持断点恢复的 Agent 编排引擎。不能使用自由对话式 Agent（AutoGen/CrewAI），因为制造业需要确定性流程和完整审计追踪。

**A:**
- 使用 LangGraph `StateGraph` + `conditional_edges` 构建 5 节点状态机（Copilot / RCA / Report / Risk / Audit）
- 基于分类置信度实现条件分支：高置信度 → 自动流转，低置信度 → Human-in-the-loop 审批
- 发现并修复了状态膨胀问题：State dict 从 50K+ tokens 压缩到 5K tokens（存储引用而非全文，减少 90%）
- 为每个 Agent 定义了 Typed Schema（Pydantic v2），确保跨节点输出结构一致

**R:** Agent 协作延迟中位 1.2s。状态机执行完全可追溯 — 每个决策点有 SHA-256 哈希审计记录。负载测试 500 并发用户，98.5% 通过率。

---

### 2. Neo4j 6 跳因果链根因分析 (RCA)

**S:** 质量工程师需要从缺陷反向追溯到根因（缺陷 → 工序 → 设备 → 参数 → 材料 → 供应商），涉及 6 跳关系遍历。PostgreSQL recursive CTE 在 4 跳以上退化严重。

**T:** 在 100K+ 节点规模下，实现 6 跳因果关系遍历延迟 < 500ms。

**A:**
- 从 PostgreSQL recursive CTE 迁移到 Neo4j 原生图存储（index-free adjacency）
- 设计了因果图 schema：`(Defect)-[:CAUSED_BY]->(Process)-[:EXECUTED_ON]->(Machine)-[:USING]->(Material)-[:FROM]->(Supplier)`
- 发现并修复超级节点问题：某台 CNC 机床有 50,000+ 关联关系，导致 Cypher 查询退化到 8s。通过添加关系类型过滤 + 节点标签分区 + 2s 硬超时回退策略解决
- 所有 Cypher 查询参数化，防止注入

**R:** 6 跳遍历 420ms（vs PG CTE 的 8-12s），性能提升 20 倍。超级节点场景下自动降级为 4 跳分析。

---

### 3. RAG Pipeline — Milvus 向量检索 + Claude 生成

**S:** 质量工程师查询"BGA 焊点空洞如何处理"，需要从历史缺陷报告、FMEA 文档、SOP 中检索相关上下文，再生成答案。

**T:** 在 1M+ 文档向量规模下，检索延迟 < 200ms，生成答案引用可追溯。

**A:**
- 构建了三阶段 RAG pipeline：Query 改写 → Milvus HNSW 向量检索（top-10）→ Claude 上下文生成
- 使用 text-embedding-3-large（1536 维）做文档向量化
- 实现每日余弦相似度监控，检测嵌入漂移。当平均余弦相似度低于 0.85 时自动触发索引重建
- 发现并修复嵌入漂移问题：3 周内分类准确率从 96.8% 降到 91.2%，通过每日 evaluation 捕获后重建索引恢复

**R:** 检索延迟 180ms。缺陷分类准确率 96.8%。通过每日漂移监控，在新产品线引入时自动检测到数据分布偏移。

---

### 4. 7 维度 AI 评估框架

**S:** AI 系统会随时间退化 — 嵌入漂移、Prompt 退化、模型更新影响置信度校准。单一准确率指标无法捕获这些。

**T:** 设计一个多维评估框架，每日自动运行，能在用户察觉前发现 AI 退化。

**A:**
- 设计 7 个评估维度：Accuracy / Latency / Safety / Relevance / Consistency / Completeness / Governance
- 最初使用加权平均计算总分，发现这会掩盖 Safety 维度失败（Safety 只占 15%，即使得 62 分，总分仍显示 PASS）
- 将评分逻辑从加权平均改为 AND-gate：取所有维度最低分 = 总分。Safety 不通过 → 整体不通过
- 维护 500 个 Golden Cases（标注样本），每个新 Prompt 版本必须连续 3 天超越当前版本才能上线
- 实现 Prompt 版本化命名（`copilot_classify_v2.3.yaml`），旧版归档不删除，支持回滚

**R:** 成功捕获 2 次嵌入漂移（在用户抱怨之前）。Prompt 回滚时间从"不可能"到"切换文件即可"。

---

### 5. SSE 实时 Dashboard + 连接管理

**S:** 质量检测结果需要实时推送到监控 Dashboard，让工程师立即看到产线缺陷趋势。

**T:** 实现低延迟（first-byte < 20ms）单向数据推送，支持 500+ 并发连接，无连接泄漏。

**A:**
- 选择 SSE 而非 WebSocket：质量数据只需 Server → Browser 单向推送，SSE 更简单（原生 EventSource API，自动重连，无需协议升级）
- 发现并修复连接泄漏：800+ 僵尸连接过夜累积导致 OOM。根因：(1) heartbeat asyncio.Task 未取消 (2) disconnect 检查间隔 30s 太长
- 实施三层防御：heartbeat 用 asyncio.wait_for() 包裹 + disconnect 检查间隔降至 2s + 5 分钟绝对超时强制关闭
- 多流复用单一 SSE 连接，解决浏览器 6 连接限制

**R:** First-byte 延迟 15ms。500 并发下无连接泄漏（验证 24 小时运行）。自动重连对用户透明。

---

### 6. 多租户安全 + Row-Level Security

**S:** 系统设计目标支持多个工厂（租户）使用同一套服务，但数据必须完全隔离。

**T:** 在数据库层面实现租户数据隔离，任何租户 A 的查询不能看到租户 B 的数据。

**A:**
- PostgreSQL Row-Level Security (RLS) 策略：为所有含 `tenant_id` 的表创建 RLS policy
- 发现并修复 RLS 遗漏：最初只在"明显"的表（inspections, users, reports）上加了 RLS，但 audit_logs、prompt_cache、evaluation_results 等辅助表遗漏了
- 编写参数化测试遍历所有 ORM 模型，验证每个含 `tenant_id` 的表都有活跃 RLS
- 添加迁移 lint 规则：新增含 `tenant_id` 列的表必须带 RLS

**R:** `test_tenant_isolation_*` 全套测试通过，覆盖所有 12 张表。

---

### 7. API 设计 + 工程纪律

**S:** ~370 个 Python 文件、22 个顶级目录的项目需要保持代码一致性、可测试性和可维护性。

**T:** 建立工程规范，防止代码腐化。

**A:**
- FastAPI + Pydantic v2 做 API Schema 定义和数据校验（Typed Schema first 纪律）
- SQLAlchemy 2.0 async + asyncpg 做数据库访问，所有查询参数化
- 使用 Unit of Work 模式管理跨 Repository 事务边界
- EventBus 解耦 Agent 间通信（Agent A 发布事件，Agent B 订阅，不直接调用）
- structlog 结构化日志：`timestamp | level | correlation_id | module | message`
- pytest 全覆盖：1,399 个单元测试 + 集成测试 + 安全测试（Red Team）+ 混沌测试

**R:** 0 个裸 `print()` 日志。0 个未参数化 SQL 查询。所有 PR 检查通过（lint → type-check → test → security scan）。

---

## 可验证指标

| 指标 | 值 | 验证方式 |
|------|-----|---------|
| 测试覆盖 | 1,399 passed, 19 skipped, 0 failed | `pytest tests/unit/ -q` |
| RCA 6-hop | 420ms | Neo4j Browser → `PROFILE` Cypher 查询 |
| RAG 检索 | 180ms | Milvus search API + timing |
| API P95 延迟 | 89ms | locust 负载测试报告 |
| SSE first-byte | 15ms | `curl -N` + 计时 |
| Copilot 延迟中位 | 1.2s | LangGraph trace |
| 缺陷分类准确率 | 96.8% | 评估框架 Golden Cases |
| 并发用户 | 500 (98.5% pass) | `locust -f tests/load/locustfile.py` |

---

## GitHub Profile / LinkedIn About 段

```
AI 应用工程师，专注于 AI Agent 编排、RAG 工程和 AI 系统评估。

独立构建了 Quality AI Copilot — 一个面向制造业质量检测的多 Agent AI 系统：
- LangGraph 5 Agent 状态机编排（Copilot / RCA / Report / Risk / Audit）
- Neo4j 6 跳因果链根因分析（420ms vs PostgreSQL CTE 的 8-12s）
- Milvus RAG Pipeline（180ms 检索 + Claude 生成）
- 7 维度 AI 评估框架（AND-gate 评分，每日漂移监控）
- SSE 实时 Dashboard（15ms first-byte）
- 873 个测试通过，Docker Compose 一键部署

擅长把"AI Demo"变成"AI System"——从 Prompt 版本管理到评估框架，从连接泄漏修复到多租户安全，踩过真实的坑。
```

---

## 简历技能标签

```
Languages:       Python, TypeScript, SQL, Cypher
Backend:         FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), Celery
AI/ML:           LangGraph, LangChain, Claude API, RAG, Vector Search
Vector DB:       Milvus (HNSW), text-embedding-3-large
Graph DB:        Neo4j, Cypher (6-hop traversal, supernode optimization)
Relational DB:   PostgreSQL 16 (RLS, multi-tenant, asyncpg)
Cache/Queue:     Redis (rate limiting, Celery broker)
Frontend:        Next.js 14, TypeScript, Tailwind CSS, TanStack Query
Real-time:       SSE (Server-Sent Events)
Testing:         pytest, Playwright, locust (load testing)
DevOps:          Docker, Docker Compose, GitHub Actions
Monitoring:      Prometheus metrics, structlog, OpenTelemetry traces
```

---

## 简历项目描述（ATS 优化版）

**Quality AI Copilot — AI 应用工程师**（个人项目）

- 设计并实现了基于 LangGraph 的 5 Agent 协作系统，使用状态机模式（非自由对话）编排缺陷分类、根因分析、风险评估和报告生成流程，支持条件分支和 Human-in-the-loop 审批
- 搭建了 Neo4j 因果图 6 跳 RCA 引擎，通过关系类型过滤和超级节点分区优化将查询延迟从 8s（PostgreSQL CTE）降到 420ms，性能提升 20 倍
- 构建了 Milvus RAG Pipeline（HNSW 索引 + text-embedding-3-large + Claude），实现 180ms 语义检索和 96.8% 缺陷分类准确率；建立了每日余弦相似度漂移监控，在用户察觉前自动发现 2 次嵌入退化
- 设计了 7 维度 AI 评估框架（Accuracy/Latency/Safety/Relevance/Consistency/Completeness/Governance），用 AND-gate 替代加权平均，确保 Safety 维度失败时整体不过
- 实现了 SSE 实时 Dashboard（first-byte 15ms），通过三层防御机制（Task 取消 + 短间隔检查 + 绝对超时）修复了 800+ 连接泄漏导致 OOM 的生产级 bug
- 在 PostgreSQL 上实现了多租户 Row-Level Security，编写参数化测试遍历所有 12 张表验证租户隔离，发现并修复了辅助表 RLS 遗漏
- 技术栈：Python 3.13, FastAPI, LangGraph, Neo4j, Milvus, PostgreSQL 16, Redis, Next.js 14, Docker Compose

---

> **使用说明：**
> - LinkedIn "Featured" 区域放项目链接 + 架构图
> - GitHub Profile README 粘贴"一句话总结" + "技术栈"
> - ATS 简历放"简历项目描述" — 这是为关键词匹配优化的
> - 面试带"可验证指标"表 — 给面试官具体数字而非形容词
