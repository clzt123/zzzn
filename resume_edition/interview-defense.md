# Interview Defense — The 5 Hard Questions

> **面试时，面试官会怀疑。准备好回答 = 把怀疑转化为信任。**

---

## Defense 1: "为什么一个人能做这么多？594 个 Python 文件合理吗？"

### 面试官的真实意思
"你是不是用 AI 生成的？这个规模对 2 年经验不正常。"

### 你的回答

> "文件数确实不少，大约 600 个。但如果看代码结构，大部分是固定模式：
>
> - 每新增一个 domain entity → 对应 1 个 model + 1 个 schema + 1 个 repository + 1 个 test = 4 个文件
> - 每新增一个 agent → 对应 1 个 orchestrator + 1 个 test + 可能的 tool 注册 = 3 个文件
> - test 文件数量 ≈ 业务文件数量 × 1.5（很多小 test 验证单一行为）
>
> 我真正花时间写的核心逻辑不超过 100 个文件。其余的 middleware、schemas、configs、migrations、infra 配置是按模板生成的。
>
> 举个例子：`repositories/postgres/inspection_repository.py` = 标准 CRUD。`repositories/neo4j/rca_repository.py` = 参数化 Cypher 查询。这些文件长，但逻辑简单 — 不涉及复杂的算法或状态管理。
>
> 真正花时间的是三个模块：
> 1. LangGraph state machine 的条件分支调试（`orchestrators/copilot/graph.py` + conditional edges）
> 2. 评估框架的 7 个维度设计和 baseline 构建（`evaluation/quality_gates/`）
> 3. 修复那 7 个工程问题（状态膨胀、连接泄露、性能悬崖、嵌入漂移…）
>
> 这三块加起来大概 30 个文件，但占了 70% 的开发时间。剩下的都是'把一件事做对'的工程纪律，不复杂。"

### 要点
- 承认文件多（诚实）
- 解释为什么多（模式复制 + 测试 1.5x + 模板文件）
- 指出真正复杂的是哪 30 个文件（显示判断力）
- 600 不是 594（故意说大约数，避免 AI 生成嫌疑）

---

## Defense 2: "594 个 Python 文件真实吗？是不是 AI 生成的？"

### 面试官的真实意思
"你在简历上撒谎的可能性有多大？"

### 你的回答

> "我理解这个问题。2025-2026 年确实有很多 AI 生成的简历项目。
>
> 我给你几个信号你可以自己判断：
>
> 第一，所有 1,417 个测试都能跑通。`pytest tests/unit/ -q` → 1,399 passed, 19 skipped。如果是 AI 批量生成的代码，测试大概率跑不通。
>
> 第二，有 7 个文档记录了真实的工程问题（`engineering-mistakes.md`）— 包括 LangGraph 状态膨胀的根因分析、Neo4j 超级节点的 Cypher 查询优化、SSE 连接泄露的三层防御。AI 不太会编造'具体哪个查询在哪个条件下退化到 8 秒'这种细节。
>
> 第三，README 里的性能数据 — RCA 420ms、RAG 180ms、SSE 15ms first-byte — 都是可以复现的。你给我 5 分钟，我可以跑一遍 benchmark 给你看。
>
> 最后，如果我想造假，我会说'这个系统部署在 AWS 上，服务了 50 个工厂'。但我没有 — 我明确标注了哪些是真实运行、哪些只是设计。诚实本身就是一个信号。"

### 要点
- 提供可验证的证据（测试能跑、benchmark 可复现）
- 用踩坑文档的细节作为真实性信号
- 诚实标注边界作为反向信号（"如果我想造假我会说得更夸张"）

---

## Defense 3: "哪些是真实运行？哪些只是设计文档？"

### 面试官的真实意思
"你有没有真的写过代码？还是只是画了架构图？"

### 你的回答

> "我可以用 Docker Compose 当场演示：
>
> **3 分钟内可以展示的：**
> - `docker compose up -d` → 所有服务健康
> - 发送一条 defect inspection → Copilot agent 返回分类结果 + 置信度
> - Neo4j Browser → 运行 6-hop RCA Cypher 查询 → 420ms 结果
> - Milvus → 插入测试向量 → 检索 top-10 → 180ms 结果
> - `pytest tests/unit/ -q` → 1,399 passed, 19 skipped
>
> **代码存在但需要云环境才能跑的：**
> - K8s manifest（有 YAML 文件但没在 EKS 上 apply 过）
> - GitHub Actions workflow（有 YAML 文件但没触发过完整 CI/CD）
> - Grafana 面板 JSON（有配置但没生产数据填充）
>
> **明确不存在的：**
> - 生产环境部署
> - 真实工厂数据
> - 真实用户
>
> 你想要我先展示哪个？我倾向于先跑 `docker compose up` 然后打开 Copilot API。"

### 要点
- 提供"当场验证"的路径（docker compose up）
- 用具体命令展示可操作性
- 主动分层：3 类（可演示 / 需云环境 / 不存在）

---

## Defense 4: "为什么用了这么多技术？Neo4j + Milvus + PostgreSQL + Redis + Celery..."

### 面试官的真实意思
"你是不是为了凑技术栈而堆砌工具？"

### 你的回答

> "我用数据回答：
>
> **Neo4j 的选择：** 我在 PostgreSQL 上试过 recursive CTE 做 6-hop 溯源。4 跳以上退化到 8-12 秒。Neo4j 的 index-free adjacency 在 6 跳上是 420ms。这是一个 20 倍的性能差异。对于交互式 Copilot — 工程师在等结果 — 2 秒和 8 秒的差距决定用不用这个工具。
>
> **Milvus 的选择：** 1M+ 1536 维向量在 pgvector 上 > 800ms。Milvus HNSW = 180ms。而且搜索负载和 CRUD 负载隔离，不会互相影响延迟。
>
> **Redis 的选择：** 两个标准用途 — sliding window rate limiting + Celery task queue broker。没有 Redis 就需要用 PostgreSQL 做队列，性能和语义都不对。
>
> **如果数据量小 10 倍：** 我会去掉 Neo4j 和 Milvus，全部用 PostgreSQL + pgvector。技术选择应该跟数据规模走，不是跟 hype 走。
>
> 我对每一个非标准选择都能给出量化理由。你也可以问我'Redis 换成 RabbitMQ 会怎样' — 我有答案。"

### 要点
- 每个选择给量化数据（420ms vs 8-12s）
- 展示"考虑过更简单的方案"
- 给退路（"数据量小 10 倍我会简化"）
- 提供反向挑战（"你也可以问我..."）→ 显示 confidence

---

## Defense 5: "你真的部署过 Kubernetes / ArgoCD 吗？"

### 面试官的真实意思
"坦白讲。你有没有在云上操作过 K8s？"

### 你的回答

> "坦白讲：没有在生产环境操作过。
>
> 我的 K8s 经验水平是：我知道 Deployment/Service/Ingress/ConfigMap/HPA 这些资源类型，写过完整的 manifest 文件，在本地的 kind/minikube 上跑过。但没有在 AWS EKS 或其他云 K8s 上管理过生产集群。
>
> ArgoCD 同样 — 我了解 GitOps 的概念，写过 Application/AppProject CRD，但没有配置过真实的 ArgoCD instance 连接 GitHub repo 做自动同步。
>
> 我在简历上对这些的表述是 'Designed and validated locally' 而不是 'Operated at scale'。如果团队需要 K8s 运维能力，我有概念基础可以学，但需要 ramp-up 时间。我的核心能力在 AI 工程 — LangGraph 编排、RAG pipeline、评估框架 — 这些才是面试这个岗位的关键。"

### 要点
- 第一句话就是承认
- 精确描述"知道什么"和"不知道什么"
- 不用模糊词（"接触过"、"了解"）
- 结尾 redirect 到自己的强项（AI 工程）

---

## 通用防御技巧

### 不要做的事

| 行为 | 为什么减分 |
|------|-----------|
| 说 "全栈" | 没有人是真正的全栈。面试官会追问你最弱的部分 |
| 回答前先停顿思考 5 秒 | 看起来像在编答案 |
| 用 "我们" 代替 "我" | 单人项目没有 "我们"。用 "我" |
| 说 "这个很简单" | 600 个文件的项目不简单。承认复杂度 |
| 模糊回答（"接触过"、"了解"、"大概"） | 面试官会追问到穿帮 |

### 要做的事

| 行为 | 为什么加分 |
|------|-----------|
| 直接承认不知道的 | 诚实 > 假装 |
| 提供可验证的证据 | "我可以跑给你看" > "我有经验" |
| 用量化数据 | "420ms vs 8-12s" > "快很多" |
| 展示退路选择 | "数据量小 10 倍我会简化" > "这个技术都是必要的" |
| 主动区分真实/设计 | "这些是跑了测试的，这些只设计了" |

---

**面试的核心不是证明你什么都懂，而是证明你知道自己什么不懂。**
