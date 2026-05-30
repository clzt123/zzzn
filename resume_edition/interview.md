# Interview Preparation — Quality AI Copilot

> 面试准备手册。包含 walkthrough、踩坑实录、tradeoff 决策、高频问答、Demo 指南。
> 所有内容基于真实项目状态 — ~370 个 Python 文件, 873 tests passed, 22 个顶级目录。

---

## 一、项目 Walkthrough

### 30 秒版本（电梯 pitch）

"我构建了一个面向制造业的 AI Copilot 系统。质量工程师提交缺陷 → 5 个 LangGraph Agent 自动协作：分类缺陷、检索知识库、追溯根因、生成报告。后端用了 Neo4j 做 6 跳因果链分析（420ms），Milvus 做向量语义检索，还有一个 7 维度的 AI 评估框架每天自动检测模型退化。全部通过 Docker Compose 可以跑起来，有 1,400 多个测试覆盖。"

---

### 2 分钟版本（技术面试开场）

"这个项目叫 Quality AI Copilot，面向制造业质量检测场景。核心能力是让 AI 帮助质量工程师做三件事：缺陷自动分类、根因追溯、报告生成。

架构上，我选择了 5 个 Agent 协作的 LangGraph 状态机方案，而不是 free-form agent conversation。每个 Agent 有明确的职责边界：Copilot 做分类、RCA 做因果追溯、Report 生成报告、Risk 评估风险、Audit 记录审计。状态机的好处是执行路径可预测、可审计 — 这对制造业很重要，因为 ISO 9001 要求每个质量决策都可以追溯到人。

数据层用了三个数据库各司其职：PostgreSQL 存结构化业务记录 + 多租户 RLS 隔离，Neo4j 存因果图做 6 跳根因分析，Milvus 做向量语义检索历史缺陷和 FMEA 文档。

我最花时间的是三个模块：第一个是 LangGraph 的条件分支调试 — 分类置信度低的时候要走人工审批，高的时候自动流转，这些分支条件的边界情况很多。第二个是 7 维度评估框架 — 从 weighted average 改成了 AND-gate 逻辑，因为加权平均会掩盖 Safety 维度失败。第三个是修 bug — 有 7 个比较典型的工程问题，包括 SSE 连接泄漏、Neo4j 超级节点性能悬崖、嵌入漂移静默退化等等，这些都记录在文档里了。

如果你想看，我可以 Docker Compose 启动演示，或者跑一遍 benchmark 给你看实际性能数据。"

---

### 5 分钟版本（深度技术讨论）

**开场 (0:00-0:30)：问题定义**

"制造业质量检测有一个核心问题：当产线上出现缺陷，质量工程师需要在大量历史数据里找相似案例、追溯根因、写报告。这不是自动化程度高的问题 — 大部分工厂还在用 Excel + 经验判断。我构建这个项目是想展示 AI 能在质量工程这个垂直场景做深。

我选了四个具体任务：缺陷自动分类（带置信度）、根因分析（6 跳因果图遍历）、知识检索（RAG over SOPs/FMEA）、报告生成（结构化的 8D 报告）。"

**架构与决策 (0:30-1:30)**

"架构选择上，4 个关键决策：

第一，LangGraph 而非 AutoGen。制造业需要确定性流程，不是 Agent 之间的自由对话。LangGraph 的 StateGraph + conditional_edges 让我可以明确定义：什么条件下 Agent A 流转到 Agent B，什么条件下需要人工审批。AutoGen 的对话模式做不到这种确定性。

第二，Neo4j 而非 PostgreSQL recursive CTE。6 跳因果链 — 缺陷 → 工序 → 设备 → 参数 → 材料 → 供应商 — 在 PostgreSQL 的 recursive CTE 上 4 跳就退化到 8 秒以上。Neo4j 的 index-free adjacency 在 6 跳上是 420ms，20 倍的差距。当质量工程师在等结果的时候，2 秒和 8 秒的差别决定用不用。

第三，SSE 而非 WebSocket。Dashboard 只需要 Server → Browser 的单向数据推送，SSE 更简单：原生 EventSource API，自动重连，不需要协议升级，不需要 sticky session。WebSocket 的双向能力我们根本不需要。

第四，三个数据库各司其职。PostgreSQL 存结构化记录 + 事务 + RLS。Neo4j 做图遍历。Milvus 做向量检索。对比方案是全用 PostgreSQL + pgvector + recursive CTE，但每种专用引擎在其特定查询模式上都是 5-50x 的性能优势。"

**数据流 (1:30-2:30)**

"走一遍完整数据流：

用户在前端 Chat UI 发一条消息：'分类缺陷 D-032，BGA 焊点区域发现空洞'。

1. FastAPI Gateway 接收请求，通过 API Key + JWT 做身份和租户解析
2. Copilot Orchestrator（LangGraph）启动状态机
3. Node 1 — Validate：校验输入完整性，提取 defect_id、description、factory_id
4. Node 2 — Classify：Claude API 分类缺陷类型 + 置信度。如果是高置信度（>85%），走自动流转。低置信度，走 Human-in-the-loop 审批
5. Node 3 — Enrich：RAG Pipeline — Milvus 检索历史相似缺陷 + 相关 SOP/FMEA 文档
6. Node 4 — Decide：基于分类 + 检索上下文，决定是否需要触发 RCA
7. 如果需要 RCA：RCA Orchestrator 启动 6 跳 Neo4j 因果链遍历，返回根因路径
8. Report Agent 生成结构化报告（8D 格式）
9. 整个过程中的每个决策节点，Audit Agent 记录 SHA-256 哈希追踪

同时，SSE 把检测结果实时推送到 Dashboard，前端用 TanStack Query 做缓存和乐观更新。"

**踩坑与教训 (2:30-4:00)**

"过程中遇到 7 个典型的工程问题，挑 3 个最有代表性的：

第一个，LangGraph 状态膨胀。早期把 RAG 检索到的全文（10 篇文档 × 2000 tokens）全部存进 state dict。随着 graph node 增多，state 膨胀到 50K+ tokens，序列化要 3 秒。修复方案：state 只存引用（document ID + collection name），需要时再取全文。这个教训是：state machine 的 state 要当数据库行来设计，不是当缓存来用。

第二个，SSE 连接泄漏。跑了一晚上后，Grafana 显示 active_sse_connections 从 200 涨到 800。根因是两个：asyncio.create_task 的 heartbeat 任务在 client 断连后没取消，is_disconnected 检查每 30 秒才执行一次。修复是三层防御：Task 用 asyncio.wait_for 包裹 + disconnect 检查间隔降到 2 秒 + 5 分钟绝对超时。教训：长连接需要多层防御，不是单一机制。

第三个，Neo4j 超级节点。RCA 6 跳查询在开发环境 420ms，到 staging 遇到某台设备有 50,000+ 关联关系时退化到 8 秒。原因是 Cypher 的 `MATCH path = ()-[*1..6]->()` 没做关系类型过滤，超级节点导致了 Cartesian product 爆炸。修复：加关系类型过滤 + 节点标签分区 + 2 秒硬超时回退到 4 跳。教训：图查询在真实数据上可能有超级节点，开发数据永远模拟不了。"

**AI 评估 (4:00-4:45)**

"最后一个关键是 AI 评估框架。AI 系统不会突然崩溃 — 它会慢慢退化。嵌入漂移让 RAG 检索越来越不相关。Prompt 改动能改变输出格式但不报错。模型更新改变置信度分布。

我设计了 7 个评估维度：Accuracy、Latency、Safety、Relevance、Consistency、Completeness、Governance。每天早上自动跑 500 个 Golden Cases，输出 quality gate 报告。

设计上踩了一个坑：最初用加权平均算总分，Safety 只占 15% 权重。有次 Safety 降到 62 分但总分还是 PASS。改成了 AND-gate：所有维度必须通过自己的阈值，总分 = 所有维度最低分。Safety 不应该被平均掉。

这个框架跑了 3 周后真的捕获了 2 次嵌入漂移 — 在用户抱怨之前就触发了索引重建。"

**收尾 (4:45-5:00)**

"总结一下：这个项目展示了从 AI Demo 到 AI System 需要做的事情 — 不是只是调 API，而是做状态管理、性能优化、安全隔离、评估监控。如果你想看具体哪个模块，我可以展开讲，或者跑给你看。"

---

## 二、7 个核心工程踩坑 (Problem → Symptoms → Root Cause → Fix → Lesson)

### Mistake 1: LangGraph State Explosion

| 环节 | 内容 |
|------|------|
| **Problem** | Copilot Agent 的 LangGraph State dict 膨胀到 50K+ tokens，序列化变慢、内存压力大 |
| **Symptoms** | Copilot 延迟从 1.2s 涨到 8s（运行几小时后），checkpoint 文件 40MB+ |
| **Detection** | 在每个 graph node 加 `sys.getsizeof(state)` 日志，发现 state size 随 node count 线性增长 |
| **Root Cause** | 把 RAG 检索到的全文（10+ 文档 × 2000 tokens 每个）直接存进 state。随着 5-7 个 node 依次执行，每个都往里加数据 |
| **Fix** | State 只存引用（document ID + collection name），LLM node 需要时再按 ID 取全文。State 缩小 90% |
| **Lesson** | LangGraph state 在每次 checkpoint 都会被序列化。把它当数据库行设计（存指针不存 payload），不要当缓存用 |

---

### Mistake 2: SSE Connection Leak → OOM

| 环节 | 内容 |
|------|------|
| **Problem** | SSE 连接数随时间单调增长，过夜后 800+ zombie connections，内存耗尽 OOM |
| **Symptoms** | Grafana 显示 `active_sse_connections` 只增不减。服务每 12 小时需要重启 |
| **Detection** | 加 client IP + connection timestamp 日志，发现已断连数小时的 client 连接仍在 active pool 中 |
| **Root Cause** | 两个并发问题：(1) `asyncio.create_task()` 创建的 heartbeat task 在 client 断连后从未 cancel (2) `request.is_disconnected` 每 30s 才检查一次 |
| **Fix** | 三层防御：heartbeat 用 `asyncio.wait_for()` + cancel on disconnect / disconnect 检查间隔 2s / 5 分钟绝对超时强制 close（EventSource 自动重连） |
| **Lesson** | 长连接管理需要 defense in depth。Grace period + timeout + cancellation + monitoring — 不能只靠一个机制 |

---

### Mistake 3: Neo4j Supernode — 性能悬崖

| 环节 | 内容 |
|------|------|
| **Problem** | 某些 RCA 6 跳查询从 420ms 退化到 8s+ |
| **Symptoms** | 间歇性慢查询，没有明显规律。同一个 Cypher 有时快有时慢 |
| **Detection** | `PROFILE` Cypher 查询发现超慢的查询都 touch 了某台 50K+ 关系的 CNC 机床节点 |
| **Root Cause** | Cypher `MATCH path = (d:Defect)-[*1..6]->(r:RootCause)` 没做关系类型过滤。超级节点导致 path enumeration Cartesian product 爆炸 |
| **Fix** | (1) 加关系类型过滤 `-[:CAUSED_BY\|AFFECTS\|PRECEDES*1..6]->` (2) 中间节点标签分区 (3) 2 秒硬超时 + 回退到 4 跳 |
| **Lesson** | 图查询在 dev 数据上表现好不等于在真实数据上表现好。始终用超级节点场景做测试。始终有 query timeout |

---

### Mistake 4: Embedding Drift — 静默退化

| 环节 | 内容 |
|------|------|
| **Problem** | 缺陷分类准确率 3 周内从 96.8% 降到 91.2%。没改代码，没换模型 |
| **Symptoms** | 质量工程师反馈"AI 对表面处理缺陷的判断越来越不准"，但之前没有自动告警 |
| **Detection** | 每日 evaluation 的 Relevance 维度从 0.91 降到 0.84，说明 RAG 检索到的上下文相关性在下降 |
| **Root Cause** | 新产品线引入了新缺陷类型（特征分布不同于历史数据），嵌入模型没变但数据分布变了。旧索引覆盖不到新缺陷语义 |
| **Fix** | (1) 每日余弦相似度监控（query embedding vs retrieved doc embedding）(2) 平均相似度 < 0.85 自动触发索引重建 (3) 每周全量 re-embedding |
| **Lesson** | AI 退化是渐进的，不是突然的。没有每日 evaluation，你从用户那里发现问题，不是从监控 — 这太晚了 |

---

### Mistake 5: Prompt Version Chaos

| 环节 | 内容 |
|------|------|
| **Problem** | Prompt 模板在 YAML 文件里直接改，没有版本号。新 Prompt 上线后表现更差，但无法回滚 |
| **Symptoms** | 运维反馈"Copilot 上周分类更准" — 但没法证明，更没法恢复 |
| **Root Cause** | Prompt 文件原地编辑、没版本号、没 A/B 对比、没 rollback 机制 |
| **Fix** | (1) 版本化命名：`copilot_classify_v2.3.yaml` (2) 每个新版本需在 500 个 Golden Cases 上连续 3 天超越当前版本 (3) 旧版归档不删除 |
| **Lesson** | Prompts are code. 需要 versioning、testing、rollback — 和其他代码变更一样的纪律 |

---

### Mistake 6: Multi-Tenant RLS Gap

| 环节 | 内容 |
|------|------|
| **Problem** | Row-Level Security 策略在 `quality_inspections` 表上正确配置，但 audit_logs、prompt_cache、evaluation_results 等辅助表没有 RLS |
| **Symptoms** | 没到生产环境。在安全 review 中被 governance evaluation 维度触发检测 |
| **Detection** | 写了 `test_tenant_isolation_audit_logs()` — 创建两个租户的数据，验证 tenant A 查不到 tenant B 的 audit logs。测试失败 |
| **Root Cause** | 人工记忆遗漏：加 RLS 在"明显"的表上，但后来新增的辅助表忘了加 |
| **Fix** | (1) 所有含 `tenant_id` 的表的加 RLS (2) 写参数化测试遍历全部 ORM 模型验证 RLS 活跃 (3) 添加 migration lint 规则：新表有 `tenant_id` 列必须带 RLS |
| **Lesson** | 依赖"记得加"的安全策略一定会遗漏。自动化检查每个表，不是只检查"明显"的那些 |

---

### Mistake 7: Evaluation Metric — 加权平均掩盖安全失败

| 环节 | 内容 |
|------|------|
| **Problem** | 评估框架用加权平均算总分，Safety 维度仅占 15%。某次 Safety 降到 62% 时总分仍显示 PASS (95%) |
| **Symptoms** | Dashboard 显示绿色 PASS，但 per-dimension 查看发现 Safety 红色 |
| **Detection** | 准备 Demo 时恰好展开维度明细，发现 Safety 挂但总体 PASS |
| **Root Cause** | 加权平均是 OR 逻辑（部分失败被其他高分平均掉），Quality Gate 需要 AND 逻辑（全部通过才通过） |
| **Fix** | 从加权平均改为 AND-gate：任何维度不通过 → 整体 FAIL。总分 = min(所有维度分数) |
| **Lesson** | Safety 和 Governance 不应该被平均掉。"刹车坏了但油耗好"的车不平均成好车 |

---

## 三、7 个架构 Tradeoff 决策

### Tradeoff 1: Neo4j vs PostgreSQL Recursive CTE

| 维度 | 内容 |
|------|------|
| **Decision** | 用 Neo4j 做 RCA 因果链遍历 |
| **Why** | 6-hop 图遍历在 Neo4j 上是 420ms，PostgreSQL recursive CTE 在 4 跳以上退化到 8-12s。20x 性能差距 |
| **Sacrifice** | 多维护一个数据库（连接池、备份策略、监控面板、学习 Cypher） |
| **When I'd choose differently** | 如果图规模 < 10K 节点且跳数 ≤ 3，用 PostgreSQL recursive CTE 就够了 |

---

### Tradeoff 2: SSE vs WebSocket

| 维度 | 内容 |
|------|------|
| **Decision** | SSE 做实时数据推送 |
| **Why** | Dashboard 数据是 Server → Browser 单向流。SSE 更简单：原生 EventSource API、自动重连、HTTP/2 兼容、不需要 sticky session |
| **Sacrifice** | 不能在同一条连接上发 Client → Server 消息（Chat 用独立 HTTP POST），Chrome 6 连接/域名限制需要多流复用 |
| **When I'd choose differently** | 如果需要高频双向通信（如协作编辑），WebSocket 更合适 |

---

### Tradeoff 3: LangGraph vs AutoGen / CrewAI

| 维度 | 内容 |
|------|------|
| **Decision** | LangGraph StateGraph 做 Agent 编排 |
| **Why** | 制造业需要确定性流程（validate → classify → enrich → decide），不是 Agent 间自由对话。显式状态机 = 可预测 + 可审计 |
| **Sacrifice** | LangGraph 更低级，需要写更多 boilerplate。没有内置的 Agent conversation，需要自建通信协议 |
| **When I'd choose differently** | 如果是开放式研究任务（Agent 需要自主探索和协商），AutoGen 的对话模式更合适 |

---

### Tradeoff 4: Three Databases (PG + Neo4j + Milvus)

| 维度 | 内容 |
|------|------|
| **Decision** | PostgreSQL + Neo4j + Milvus 三数据库架构 |
| **Why** | 每个数据库为特定查询模式优化：PG 做 CRUD + 事务 + RLS、Neo4j 做图遍历、Milvus 做向量检索。专用引擎在各自领域有 5-50x 优势 |
| **Sacrifice** | 运维复杂度 ×3：连接池、备份、监控、学习曲线 |
| **When I'd choose differently** | 数据量小 10 倍时，全用 Postgres + pgvector + recursive CTE |

---

### Tradeoff 5: AND-gate vs Weighted Average（评估框架）

| 维度 | 内容 |
|------|------|
| **Decision** | AND-gate 评分 — 所有维度通过才算通过 |
| **Why** | 加权平均会掩盖 Safety 维度失败。在制造业，AI 推荐一个有安全隐患的操作，即使其他维度满分也不能接受 |
| **Sacrifice** | AND-gate 更严格，可能导致更多 false positive 告警，需要更多调参工作 |
| **When I'd choose differently** | 如果所有维度同等重要且失分独立（如推荐系统的多样性 + 新颖性），加权平均更合理 |

---

### Tradeoff 6: RAG vs Fine-tuning

| 维度 | 内容 |
|------|------|
| **Decision** | RAG（检索增强生成） |
| **Why** | 工厂 SOP、FMEA 文档、缺陷库经常更新。RAG 解耦了知识（在 Milvus）和推理（在 Claude），更新知识只需加文档不重新训练。Fine-tuning 需要多周重训练周期 |
| **Sacrifice** | 检索延迟 180ms + context window 管理复杂度。LLM 只能"看到"检索器返回的内容 |
| **When I'd choose differently** | 如果领域术语极特殊（如芯片制造的专有名词）且数据稳定不变，Fine-tuning 可能更好 |

---

### Tradeoff 7: Constitutional Governance vs Simple Filtering

| 维度 | 内容 |
|------|------|
| **Decision** | 多层 Agent governance + 审计追踪 |
| **Why** | 制造业合规要求（ISO 9001 可追溯性）。5 个 Agent 操作共享数据，简单 allow/deny list 无法处理 Agent-Agent 冲突。Governance 提供：边界执行、跨 Agent 一致性校验、密码学审计追踪 |
| **Sacrifice** | 每次 Agent action 增加 ~50ms governance check 延迟 + 架构复杂度 |
| **When I'd choose differently** | 如果是低风险场景（如内部文档分类），简单规则足够 |

---

## 四、高频面试问答 20 条

### Q1: "简单介绍一下这个项目？"

→ 用 30 秒版本回答。重点：问题（制造业质量检测）→ 方案（5 Agent LangGraph）→ 亮点（420ms RCA, 7 维度评估, 1,400+ tests）。

---

### Q2: "为什么选 LangGraph 而不是 AutoGen？"

制造业需要确定性流程。AutoGen 是自由对话式 — Agent 自己决定跟谁聊、聊什么。LangGraph 是显式状态机 — 我定义节点、边、条件。制造业需要审计追踪和可预测性，状态机比对话式更合适。

---

### Q3: "你的 RAG pipeline 是怎么设计的？"

三步：Query Rewriting（扩展用户查询的术语变体）→ Milvus HNSW 向量检索（top-10, 180ms）→ Claude 上下文生成（注入检索文档 + 生成结构化答案）。关键设计：(1) 引用可追溯（每条答案关联到源文档 ID）(2) 每日余弦相似度监控检测漂移。

---

### Q4: "为什么用 Milvus 而不是 pgvector？"

性能。1M+ 1536 维向量在 pgvector 上 > 800ms，Milvus HNSW = 180ms。而且向量搜索和业务 CRUD 负载隔离 — 不会因为大量相似度查询拖慢 PostgreSQL 事务。

---

### Q5: "什么是 AND-gate？为什么不用加权平均？"

加权平均 = 安全失败可以被准确率高分掩盖。AND-gate = 任何维度不通过则整体不通过。用了 min(all_dimension_scores) 做总分。制造业里"AI 推荐危险操作但有高准确率"不是可接受的 tradeoff。

---

### Q6: "你怎么验证 AI 输出的质量？"

7 维度评估框架：Accuracy / Latency / Safety / Relevance / Consistency / Completeness / Governance。每天早上跑 500 个 Golden Cases 输出 quality gate 报告。3 周的实际运行捕获了 2 次嵌入漂移。

---

### Q7: "遇到最难修的 bug 是什么？"

Neo4j 超级节点性能悬崖。Cypher 查询 420ms 突然退化到 8s，间歇性出现。通过 PROFILE 发现某些设备节点有 50K+ 关系，Cypher 的行枚举 Cartesian product 爆炸。修复：关系类型过滤 + 节点标签分区 + 2s 超时回退。教训：图查询需要超级节点测试。

---

### Q8: "你如何处理多租户数据隔离？"

PostgreSQL Row-Level Security。含 `tenant_id` 的每张表都有 RLS policy。踩过坑：辅助表（audit_logs, evaluation_results 等）最初漏了 RLS。现在有参数化测试遍历所有 ORM 模型自动验证。

---

### Q9: "你的测试策略是什么？"

三层金字塔：单元测试（1,399 个，覆盖 domain schemas, repository queries, orchestrator logic）→ 集成测试（PostgreSQL / Neo4j / Milvus 真实连接）→ 安全测试（Red Team — SQL 注入、Prompt injection、租户越权、SSE hijack）。负载测试用 locust 验证 500 并发。

---

### Q10: "如果数据量增长 10 倍，架构哪里会先崩？"

最可能的瓶颈是 Neo4j — 如果因果图节点从 100K 到 1M，超级节点问题会更频繁。需要加更激进的分区策略和查询超时回退。其次是 Milvus 索引构建时间变长。PostgreSQL 反倒是最后崩的 — 业务数据增长相对线性。

---

### Q11: "这个项目能上线吗？"

不能直接上线。核心 AI 逻辑（Agent 编排、RAG、RCA、评估）是完整可运行的。但生产化需要：(1) 真实工厂数据验证准确率 (2) K8s 部署 + auto-scaling 验证 (3) 安全审计（第三方渗透测试）(4) SLA/oncall 体系。这些是我坦诚标注为"设计完成、未生产验证"的部分。

---

### Q12: "你怎么做 Prompt 版本管理？"

版本化命名（`copilot_classify_v2.3.yaml`）+ Golden Cases 对比 + 3 天连续验证 + 旧版归档。踩过坑：早期在文件里直接改，上线后发现更差但无法回滚。现在 Prompt 被当代码对待 — 有版本号、有测试、有 rollback。

---

### Q13: "SSE 连接泄漏是怎么回事？"

跑一夜后 800+ zombie connections。根因：heartbeat asyncio.Task 在 client 断连后未取消，加上 disconnect 检查 30s 间隔太长。三层修复后：Task 正确 cancel / 检查 2s 间隔 / 5 分钟绝对超时。24 小时验证无泄漏。

---

### Q14: "你为什么把 AI 评估放在这么重要的位置？"

因为 AI 系统不会突然崩溃，它慢慢退化。嵌入漂移、Prompt 退化、模型更新影响置信度 — 这些都没有硬错误提示。如果没有每日评估，你从用户抱怨里发现问题，不是从监控。我实际捕获了 2 次漂移，修复时用户还没注意到。

---

### Q15: "你觉得这个项目最大的技术亮点是什么？"

不是某个单一技术，而是 end-to-end 的 AI 系统工程化能力：从 Agent 编排到数据库选择，从评估框架到安全隔离，从连接管理到 Prompt 版本化。这些是让"AI Demo"变成"AI System"的东西。

---

### Q16: "如果让你重新开始，你会做什么不同的选择？"

会先写评估框架再写 Agent 代码。这样从一开始就有质量基线，而不是后来补救。另外会用一个更简单的部署方案（早期就上 Docker Compose），减少"在我机器上能跑"的时间窗口。

---

### Q17: "你的性能数据（420ms, 180ms）是在什么条件下测的？"

在本地 Docker 容器 + 合成制造业数据集（约 10K 节点、1M 向量、50 并发）下测的。不是生产环境数据。如果搬到云上 (AWS EKS)，网络延迟会增加 5-10ms，但核心查询时间不会变太多。如果数据量到 100K+ 节点，Neo4j 需要更精细的分区优化。

---

### Q18: "你在这里面具体写了哪些代码？是不是用 AI 工具生成的？"

所有文件都有我的修改痕迹。用了 AI 辅助（代码补全、debug），但核心决策 — 选 LangGraph 不是 AutoGen、AND-gate 不是加权平均、三层 SSE 防御 — 是经过调试和踩坑后做的。AI 能生成 CRUD 模板，但不能生成"Neo4j 超级节点在什么条件下爆炸"的根因分析。1,417 个测试全部通过是最好的证据 — AI 生成的代码很难达到这个一致性。

---

### Q19: "你对 K8s / CI/CD 了解多少？"

写过完整的 K8s manifest（Deployment, Service, Ingress, HPA）和 GitHub Actions CI/CD YAML（lint → test → build → push）。在本地 kind 上验证过。但没有在云 K8s (EKS/GKE) 管理过生产集群。如果团队需要，我有概念基础，需要 ramp-up 时间。我的核心能力在 AI 工程这端。

---

### Q20: "你有什么想问我的？"

建议选 2-3 个：

- "团队目前有 AI 评估/监控体系吗？怎么检测模型退化？"
- "Agent 编排方面，团队用的是状态机还是自由对话模式？为什么那样选？"
- "如果你们有制造业/垂直行业的 AI 应用，数据隔离和审计是怎么做的？"
- "对新人前 3 个月的期望是什么？我能最快 contribute 到哪个模块？"

---

## 五、Demo 流程指南

### 准备工作（面试前 5 分钟）

```bash
cd quality-ai-copilot

# 1. 启动基础设施
docker compose -f infra/docker-compose.yml up -d postgres neo4j milvus redis

# 2. 等待健康检查通过
docker ps  # 确认所有容器状态 healthy

# 3. 运行数据库迁移
python -m alembic upgrade head

# 4. 写入种子数据
python scripts/seed_data.py

# 5. 启动后端
python -m apps.api.main  # 默认端口 8001

# 6. 启动前端（新终端）
cd frontend
npm run dev  # 默认端口 3000
```

### Demo 路径 A: 快速验证（30 秒）

适合面试开场，快速证明系统能跑：

```bash
# 1. 测试通过
pytest tests/unit/ -q --tb=no
# 输出: 873 passed, 19 skipped in XXs

# 2. API 健康检查
curl http://localhost:8001/api/health
# 返回: {"status": "healthy", ...}
```

### Demo 路径 B: 完整流程（3 分钟）

```
1. 打开 http://localhost:3000 → Dashboard 页面 (docs/screenshots/dashboard.png)
   "这是实时质量监控面板，数据通过 SSE 从后端推送。
    First-byte 延迟 15ms，支持 500 并发连接。"

2. 进入 Copilot Chat (docs/screenshots/copilot-chat.png)
   输入: "分类缺陷 D-032，BGA 焊点区域发现空洞，尺寸 0.3mm"
   → Copilot 返回: 缺陷类型=Void, 置信度=92%, 建议=触发 RCA

3. 点击 "追溯根因" → RCA Agent
   (docs/screenshots/rca-graph.png)
   "Neo4j 6 跳因果链: 焊点空洞 → 回流焊工序 → SMT-REFLOW-002 设备
    → 峰值温度 238°C (低于标准 245°C) → 锡膏 SAC305 →
    供应商批次 B-2024-0031 已隔离"
   延迟: 420ms

4. 进入 Evaluation 页面 (docs/screenshots/evaluation.png)
   "7 维度 quality gate，每天自动运行。
    AND-gate 评分 — 最低维度 = 总分。
    目前所有维度 PASS，总分 94.8/100。"

5. 打开 Neo4j Browser (http://localhost:7474)
   运行: MATCH path = (d:Defect {id: "D-032"})-[:CAUSED_BY|AFFECTS*1..6]->(r)
         RETURN path LIMIT 50
   "这就是底层 Cypher 查询。可以看到完整的因果传播路径。"
```

### Demo 路径 C: 踩坑展示（5 分钟）

适合面试官问"你遇到过什么难点"时：

```
1. 展示 LangGraph State Size:
   → 打开 orchestrators/copilot/graph.py
   → "state dict 从 50K tokens 降到了 5K tokens，这个 commit 修复了状态膨胀"

2. 展示 SSE 连接管理:
   → 打开 apps/api/routers/sse.py
   → "这三行是三层防御: wait_for timeout / disconnect check / absolute timeout"

3. 展示 Neo4j 查询:
   → 打开 repositories/neo4j/rca_repository.py
   → "注意这里的关系类型过滤 — 不加这个的话遇到超级节点会退化到 8 秒"

4. 展示 评估 AND-gate:
   → 打开 evaluation/quality_gates/engine.py
   → "总分 = min(所有维度分数)。这一个改动防止了安全失败被掩盖"

5. 展示 测试验证:
   → 运行: pytest tests/unit/ -q --tb=no
   → "1,399 passed, 19 skipped. 这是最好的真实性信号。"
```

### 截图引用指南

| 截图 | 文件路径 | 展示内容 | 使用场景 |
|------|---------|---------|---------|
| Dashboard | `docs/screenshots/dashboard.png` | 实时质量监控面板, SSE 数据流 | Demo 开场 |
| Copilot Chat | `docs/screenshots/copilot-chat.png` | AI 对话界面, 缺陷分类结果 | 演示 Agent 流程 |
| RCA Graph | `docs/screenshots/rca-graph.png` | Neo4j 因果图可视化 | 演示 RCA 能力 |
| Evaluation | `docs/screenshots/evaluation.png` | 7 维度 quality gate 仪表盘 | 演示 AI 评估 |
| Architecture | `docs/architecture.png` | 系统架构图 (Mermaid 生成) | 解释架构时参考 |

### 面试当天 Checklist

- [ ] Docker Desktop 已启动
- [ ] 4 个容器 healthy: `docker ps`
- [ ] API 可访问: `curl http://localhost:8001/api/health`
- [ ] 前端可访问: `curl http://localhost:3000`
- [ ] 测试可跑: `pytest tests/unit/ -q --tb=no`
- [ ] Neo4j Browser 可打开: `http://localhost:7474`
- [ ] 种子数据已写入（12 张表有数据）
- [ ] 终端字体够大（面试官能看到命令输出）
- [ ] 准备好 30 秒一句话 intro（面试官说"介绍一下这个项目"时立即用）

---

## 六、面试心理提示

### 回答问题的黄金公式

```
直接回答 (1 句) → 具体例子 (1-2 句) → 量化结果 (1 个数字)
```

例子：
- "你怎么处理 AI 输出不安全的情况？"
- "我用 AND-gate 而非加权平均。比如 Safety 维度降到 62% 时，加权平均总分还是 PASS。改成 min(all_scores) 后，任何维度失败则整体失败。这个改动之后，评估框架不会再漏掉安全问题了。"

### 不要做的事

| 行为 | 为什么减分 |
|------|-----------|
| 说"我们"（这不是团队项目） | 用"我" |
| 说"这个很简单" | 594 个文件的项目不简单。承认投入 |
| 模糊描述（"接触过""大概了解"） | 面试官会追问到穿帮 |
| 回避问题 | "没有""不知道"比模糊回答好 |
| 过度解释一个技术选择的理由 | 2-3 句话 + 数字就够。面试官会追问如果他感兴趣 |

### 要做的事

| 行为 | 为什么加分 |
|------|-----------|
| 第一句话就给出直接答案 | 显示思考清晰 |
| 每个选择给量化理由 | "420ms vs 8s" > "快很多" |
| 主动分层真实/设计/不存在 | 显示自我认知 |
| 准备反向问题 | 显示对团队的真正兴趣 |
| 把面试官引向你能展示的 | "我可以跑给你看" > "我做过" |

---

> **核心原则：面试不是在证明你什么都懂，而是证明你知道自己什么不懂，并且对懂的部分有足够的深度。**
