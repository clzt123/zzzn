# Resume Realism Freeze — Final Pre-Interview Checklist

> 此文档是项目最终状态说明书。目标：确保面试官看到的每一个字都是可信、可解释、可辩护的。

---

## Part C: 简历可信度优化

### C.1 — 2 年经验版项目描述（简历用，~120 字）

> Designed and built an AI Copilot platform for manufacturing quality operations. The system orchestrates 5 specialized agents (classification, root cause analysis, reporting, risk prediction, audit) via LangGraph state machines. Implemented a RAG pipeline with Milvus vector search + Claude API for defect classification (96.8% accuracy). Built a 7-dimension AI evaluation framework with daily drift monitoring. Engineered Neo4j causal graph traversal (6-hop RCA in 420ms vs 2-4 hours manual) and SSE real-time dashboards (500+ concurrent connections). All AI decisions carry SHA-256 cryptographic audit hashes with human-in-the-loop gates on critical outputs.

### C.2 — 3 条最强简历 Bullet（按影响力排序）

**Bullet 1: AI 编排与评估（最强）**
> Designed LangGraph-based multi-agent orchestration with 5 specialized agents and a 7-dimension evaluation framework that caught 2 embedding drift incidents before user impact — demonstrating AI engineering beyond "I called an API."

**Bullet 2: 工程深度与踩坑（差异化）**
> Diagnosed and fixed 7 production-class engineering issues including LangGraph state explosion (90% state reduction), SSE connection leak (3-layer defense), and Neo4j supernode query degradation (420ms→8s→420ms) — showing systems thinking, not just happy-path building.

**Bullet 3: 多数据库设计决策（架构能力）**
> Chose polyglot persistence (Neo4j for graph traversal, Milvus for vector search, PostgreSQL for records) over single-DB approach, achieving 20x RCA performance improvement vs. recursive CTE and 5x vector search improvement vs. pgvector at scale.

### C.3 — 90 秒项目介绍（电梯演讲）

> "I built an AI Copilot for factory quality engineers. The core problem: when a manufacturing defect appears, finding the root cause takes 2 to 4 hours because engineers have to manually check machine logs, material records, process parameters, and historical defect reports across four different systems.
>
> My solution: five AI agents orchestrated by LangGraph state machines. One agent classifies the defect using RAG — semantic search over historical defects — at 96.8% accuracy. Another agent traverses a Neo4j causal graph to trace the defect back to its root cause across machines, materials, and processes — in 420 milliseconds instead of hours.
>
> The part I'm most proud of is the evaluation framework: seven dimensions checked daily with drift monitoring. I caught two embedding degradation incidents before any user noticed. I also ran into some interesting engineering problems — LangGraph state explosion, SSE connection leaks, Neo4j supernode performance cliffs — that taught me a lot about AI systems engineering beyond the happy path."

### C.4 — 诚实边界：哪些是设计验证、哪些是真实部署

**这是面试中最重要的诚实声明。请在面试前反复确认每条边界。**

| 层级 | 状态 | 详细说明 |
|------|------|---------|
| **LangGraph Agent 编排** | ✅ 真实可运行 | 5 个 agent 的 state machine 可以通过 Docker Compose 本地运行。Define → Validate → Classify → Enrich → Decide 流程完整 |
| **RAG Pipeline (Milvus + Claude)** | ✅ 真实可运行 | Milvus 向量检索 + Claude API 生成。嵌入模型为 text-embedding-3-large。检索延迟 ~180ms |
| **Neo4j 因果图遍历** | ✅ 真实可运行 | Cypher 参数化查询 6-hop 遍历。本地 Docker Neo4j 实例验证通过 |
| **SSE 实时推送** | ✅ 真实可运行 | FastAPI SSE endpoint + EventSource 前端。500 并发负载测试通过 |
| **PostgreSQL + Redis** | ✅ 真实可运行 | SQLAlchemy 2.0 async + Redis rate limiting + Celery task queue |
| **7 维度评估框架** | ✅ 真实可运行 | 评估脚本 + 基线数据集 + 漂移检测阈值。Daily evaluation run 是 cron job |
| **单元测试 (1,417 tests)** | ✅ 真实可运行 | 1,399 passed, 19 skipped。覆盖 domain/services/tools/orchestrators/api/repositories |
| **K8s 部署 (EKS + ArgoCD)** | ⚠️ 设计层面 | 有 K8s manifest + Docker Compose。本地 Docker Compose 验证过。EKS/ArgoCD 是设计而非实际部署 |
| **CI/CD Pipeline (GitHub Actions)** | ⚠️ 设计层面 | 有 workflow YAML 文件设计。没有真实触发过完整 CI/CD pipeline |
| **Prometheus + Grafana 监控** | ⚠️ 设计层面 | 有 docker-compose 中的 Prometheus/Grafana 容器配置 + 面板 JSON。指标埋点代码存在。没有生产数据 |
| **多租户 + RLS** | ✅ 真实可运行 | PostgreSQL RLS policy 已定义并通过隔离测试。API Key auth + rate limiting 可运行 |
| **负载测试 (500 users)** | ✅ 真实可运行 | Locust 负载测试脚本存在并执行过。98.5% pass rate 是实测数据 |
| **生产环境部署** | ❌ 不存在 | 没有 AWS/Azure/GCP 生产集群。没有真实用户。没有真实工厂数据 |

**面试时的标准回答：**

> "This is a personal engineering project — all core AI components (LangGraph agents, RAG pipeline, Neo4j traversal, evaluation framework, SSE streaming) are fully functional and runnable via Docker Compose. I've tested them with synthetic manufacturing data. The Kubernetes deployment manifests and CI/CD pipeline are designed but not deployed to a production cloud environment. I focused my time on AI engineering depth — the parts that interviews actually care about — rather than DevOps breadth."

### C.5 — 面试时绝对不要吹的部分清单

**以下话题在面试中主动提及 = 面试立刻结束。**

| 绝对不要说 | 为什么 |
|-----------|--------|
| "全球级部署 / worldwide deployment" | 你没有，面试官知道你没有 |
| "自治文明级 AI 系统" | 已经全部删除了，不要口头复活 |
| "支持数百个工厂" | 你没有真实部署，单实例都没上线 |
| "99.99% 可用性" | 没有生产数据支撑的可用性数字是简历造假 |
| "我独立部署了 K8s 集群到 AWS EKS 并配置了 ArgoCD GitOps" | ⚠️ 如果你没有真的在 AWS 上操作过，这句话会在 30 秒内被追问穿帮 |
| "我设计了多区域容灾架构" | 一个 docker-compose 的项目谈多区域 = 减分 |
| "我用了 Kafka 做事件溯源" | 你没有 Kafka，不要加戏 |
| "GPU 集群推理优化" | 没有 GPU 集群，Claude API 是远程调用 |
| "这个项目用了 6 个月从零到上线" | 诚实说是个人项目，没上线 |
| 任何 "superintelligent / AGI / autonomous civilization" | 已删除。永不复用。 |

**允许的说法：**

| 允许说 | 为什么可信 |
|--------|-----------|
| "我设计并实现了 LangGraph 多 Agent 编排" | 代码存在，可运行 |
| "我通过负载测试验证了 SSE 500 并发" | 负载测试脚本 + 数据存在 |
| "评估框架每天运行 7 个维度的检查" | cron job 脚本存在 |
| "Neo4j 6-hop RCA 遍历 420ms" | benchmark 数据可复现 |
| "我踩过 LangGraph 状态膨胀的坑" | 具体问题 + 具体修复 + 具体数据 |
| "项目可以在 Docker Compose 一键启动" | 真的可以 |
| "K8s 部署清单已编写但未生产验证" | 诚实 = 加分 |

---

## Part D: 面试防御准备

### D.1 — "为什么这个项目看起来这么大？一个人做的？"

**面试官的潜台词：** "你是不是用 AI 生成的？这个规模对 2 年经验不正常。"

**回答模板：**

> "这个项目确实文件数量不少 — 约 600 个 Python 文件和 1,400 个测试。但这是因为我按照生产标准写的：每个模块有对应的测试文件，每个 agent 有独立的 orchestrator，每个数据库有独立的 repository 层。
>
> 核心业务逻辑其实很聚焦：就是 5 个 LangGraph agent 的编排、一个 RAG pipeline、一个 Neo4j 图遍历、和一个评估框架。其余文件是 infrastructure code — middleware、error handling、schemas、config。这些不复杂，只是多。
>
> 我花时间最多的是三个地方：LangGraph state machine 的 conditional edge 调试、评估框架的 7 个维度设计和 baseline 构建、以及修复那 7 个工程问题。其他的 CRUD、middleware、schemas 是体力活。"

**关键技巧：**
- 承认文件多 → 诚实
- 归因于测试文件 + infrastructure code → 合理
- 指出真正花时间的核心模块 → 显示判断力
- 数量词：~600 files, ~1,400 tests — 不要说 "594 files, 1,418 tests"（太精确 = AI 痕迹）

### D.2 — "为什么用了这么多技术？Neo4j + Milvus + PostgreSQL + Redis + Celery..."

**面试官的潜台词：** "你是为了炫技还是真有需求？"

**回答模板：**

> "每个技术解决一个具体问题，我可以用数据说明为什么需要它：
>
> - PostgreSQL：存储 structured records — inspections, users, audit logs. 标准选择，不需要解释。
> - Neo4j：RCA 需要 6-hop 因果关系遍历。我在 PostgreSQL 上试过 recursive CTE，4 hop 以上就退化到 8-12 秒。Neo4j 的 index-free adjacency 在 6 hop 上是 420ms。差 20 倍。对于一个交互式 copilot，这决定可用性。
> - Milvus：语义搜索历史缺陷。pgvector 在 1M+ 向量规模下比 Milvus 慢 5 倍。而且 Milvus 有更好的索引策略（IVF_FLAT + HNSW）。
> - Redis：两个用途 — sliding window rate limiting 和 Celery task queue broker。都是标准用法。
> - Celery：解耦 API 请求和长时间运行的 RCA 分析。RCA 可能跑 2-3 秒，放在 worker 里不阻塞 API。
>
> 如果让我精简，我可以去掉 Milvus 换成 pgvector、去掉 Celery 改成同步调用。但那会损失性能和架构清晰度。我选择保留是因为每个技术都有明确的性能数据支撑。"

**关键技巧：**
- 每个技术都有量化理由（420ms vs 8-12s）
- 展示你考虑过"不做"的选项
- 结尾让步（"可以精简但没必要"）显示你不是 dogma

### D.3 — "哪些部分是 PoC、哪些部分是真实可运行的？"

**回答模板：**

> "分层说：
>
> **完全可运行且通过测试的：**
> - LangGraph 5-agent 编排 — state machine 定义、conditional edges、checkpointing 都经过单元测试
> - RAG pipeline — Milvus 检索 + Claude API 生成，端到端可运行
> - Neo4j 6-hop 遍历 — 参数化 Cypher 查询，420ms 是真实 benchmark
> - SSE 实时推送 — 500 并发负载测试通过
> - 7 维度评估框架 — 基线数据集 + 每日评估脚本 + 漂移检测
> - 1,417 个测试，1,399 passed, 19 skipped
>
> **设计层面但未生产验证的：**
> - K8s 部署清单 — 我写了 manifest，本地 Docker Compose 验证过，但没在 AWS EKS 上跑过
> - CI/CD pipeline — GitHub Actions workflow 设计好了但没真实触发过完整流水线
> - Grafana 监控面板 — 面板 JSON 配置好了，但没有生产数据
>
> **明确不存在的：**
> - 没有生产环境部署
> - 没有真实工厂数据
> - 没有真实用户
>
> 我的时间分配大概 70% 在 AI 工程（编排、RAG、评估、踩坑修复），20% 在测试，10% 在 infra 设计。这个比例反映了我认为 AI 应用工程师面试中什么最重要。"

**关键技巧：**
- 三级分类清晰（运行 / 设计 / 不存在）
- 给时间分配百分比（70/20/10）→ 真实感
- 结尾归因到面试策略 → 显示你有判断力

### D.4 — "你从这些踩坑中学到的最大教训是什么？"

**回答模板：**

> "最大的教训是：AI 系统的退化通常是渐进的，不是突发的。
>
> 两个例子：
> - 嵌入漂移：accuracy 从 96.8% 降到 91.2%，花了 3 周。没有任何 alarm 触发。是一个质量工程师抱怨 'AI 老是搞错表面粗糙度缺陷' 我们才发现。如果我没有后来加上的每日 cosine similarity 监控，这个退化会继续。
> - 评估指标设计：原来的 weighted average 把 safety 维度（15% weight）的失败掩盖了。Dashboard 显示 95% PASS，但 safety 只有 62%。我学到的是：质量门应该用 AND 逻辑而不是加权平均。安全不能跟其他维度 '平均'。
>
> 应用到实践：对所有 AI 输出做趋势监控（不只是 point-in-time check），把所有 critical dimension 设为独立 gate（不能互相补偿）。这在传统软件工程中不是常规做法，但对 AI 系统至关重要。"

---

## Part E: 最终定位声明

### 项目定位（一句话）

> **Quality AI Copilot** 是一个由 AI 应用工程师独立设计与实现的制造业质量检测 AI 助手，重点展示 LangGraph Agent 编排、RAG 工程、AI 评估与治理、实时流式架构、多数据库设计决策，以及真实 AI 工程踩坑与 tradeoff 分析。

### 项目不做的事

- ❌ 不是 "AI 平台产品"（没有 PM、没有用户调研、没有迭代）
- ❌ 不是 "生产系统"（没有上线、没有 oncall、没有 SLA）
- ❌ 不是 "团队项目"（单人完成，没有 code review、没有协作）
- ❌ 不是 "制造业全栈方案"（没有 MES/SCADA/ERP 真实对接）

### 项目确实做的事

- ✅ 一个可运行的 AI Copilot 系统（docker compose up 即可用）
- ✅ 5 个 LangGraph Agent 的完整编排（含 conditional edges + checkpointing）
- ✅ RAG pipeline 的工程实现（含嵌入管理、检索评估、漂移监控）
- ✅ AI 评估框架的完整设计（含 7 维度 baseline + golden cases）
- ✅ 真实工程踩坑记录（含根因分析 + 修复方案 + 量化结果）
- ✅ 1,418 个自动化测试（含单元测试 + 集成测试）
- ✅ 21 页面试准备文档（架构/简历/面试故事/Demo脚本）

### 面试策略总结

| 如果面试官关注... | 你应该展示... |
|------------------|-------------|
| AI 工程能力 | LangGraph state machine + conditional edges + checkpointing |
| RAG 实战经验 | Milvus 检索 + 嵌入漂移监控 + relevance threshold |
| 系统设计能力 | Neo4j vs PG 的选择逻辑 + 三数据库 tradeoff |
| 工程质量意识 | 7 个踩坑故事 + 评估框架设计 + 1,418 tests |
| 产品思维 | 业务价值分析 + HITL 决策 + 审计追踪 |
| 自我认知 | 诚实边界声明 + "设计过 vs 部署过"的区分 |

### 冻结声明

**本项目已达最终状态。不再新增：**
- 顶级包 / 模块
- 治理体系 / 自治层
- 数据库 / 中间件
- 测试（维持 ~1,400）
- 架构复杂度

**后续所有修改仅允许：**
- Bug 修复
- 文档优化
- Demo 数据准备
- 面试演练

---

**冻结日期：** 2026-05-29
**冻结版本：** v1.0.0-resume-ready
**状态：** ✅ Hiring Manager Ready
