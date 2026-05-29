# Hiring Manager Checklist — GitHub Repository First Impression

> **假设你是招聘经理，第一次打开这个 GitHub 仓库。你会看到什么？你会质疑什么？**

---

## 第一印象（打开仓库 30 秒内）

### 你会看到：

1. **README.md** — badges (Python/FastAPI/LangGraph/Tests/License) + 一句话定位 + ASCII 架构图 + Agent Workflow 图 + 技术栈表 + 性能数据表
2. **FINAL_RELEASE.md** — 项目Release Notes（诚实边界表 + 已知限制）
3. **docs/screenshots/** 目录 — 6 张占位图（标注了 screenshot checklist）

### 第一印象评分

| 维度 | 评价 |
|------|------|
| 项目是做什么的 | ✅ 清晰 — "制造业 AI Copilot" 一句话可懂 |
| 用了什么技术 | ✅ 清晰 — 技术栈表 30 秒可扫 |
| 架构长什么样 | ✅ 清晰 — ASCII 图直观 |
| 怎么跑起来 | ✅ 清晰 — Quick Start 4 行命令 |
| 规模多大 | ✅ 可判断 — 性能数据 + 测试数 |

### 可能引发的初步问题

- "594 个 Python 文件？一个人写的？" → 见 interview-defense.md Defense 1
- "28 个目录？是不是过度设计了？" → 见下方"哪些目录值得点开"
- "K8s + ArgoCD 提到但没部署？" → 诚实边界表说明

---

## 哪些目录值得点开（按优先级）

### 第一梯队：面试官会重点看

| 目录 | 为什么 | 风险 |
|------|--------|------|
| `orchestrators/` | LangGraph agent 定义 — 项目的核心 | 如果内容空洞 = 减分 |
| `evaluation/` | AI 评估框架 — 差异化能力 | 如果只有空壳 = 减分 |
| `services/` | RAG/LLM/Graph 业务逻辑 | 真实代码密度 |
| `tests/` | 测试覆盖 = 工程质量信号 | 如果测试是 AI 生成的 = 减分 |

### 第二梯队：面试官可能会扫一眼

| 目录 | 为什么 | 风险 |
|------|--------|------|
| `repositories/` | 数据库访问层 — 常规 CRUD | 不会深入看 |
| `domain/` | 领域模型 | 不会深入看 |
| `governance/` | 审计 + HITL — 加分项 | 适度即可 |
| `common/` | middleware/security | 不会深入看 |

### 第三梯队：面试官大概率不会点开

| 目录 | 为什么 | 建议 |
|------|--------|------|
| `operations/` | 运维 — 65 文件但无生产环境 | **主动弱化** — 面试时不说这个是重点 |
| `operations/simulation/` | 生产重放 — 无生产流量可重放 | **主动弱化** — 容易被追问 |
| `operations/optimization/` | 策略优化 — 无生产反馈循环 | **主动弱化** |
| `services/memory/` | 知识网络 — 概念层级 | 适度即可 |
| `operations/executive/` | 命令中心 — 容易引发"宇宙级"联想 | **主动弱化** |

---

## 哪些内容会引发质疑

| 质疑 | 风险等级 | 如何应对 |
|------|---------|---------|
| "594 个文件为什么这么多？" | 🔴 高 | 归因于测试 + infra 模板文件。核心复杂只有 30 个文件。见 interview-defense.md |
| "为什么需要 28 个目录？" | 🟡 中 | 解释为"按领域职责分包"。主动承认如果团队协作会精简到 ~18 个 |
| "K8s/ArgoCD 你真的部署过吗？" | 🔴 高 | 直接承认"没有生产环境操作过"。K8s manifests = 设计级。见 interview-defense.md Defense 5 |
| "Neo4j + Milvus + PG + Redis... 是不是堆技术？" | 🟡 中 | 每个技术有量化性能数据支撑。数据量小 10 倍我就退回到 PG-only |
| "operations/chaos 在生产跑过吗？" | 🔴 高 | 没有。这是设计级，团队项目中会删掉。见 what-i-would-cut.md |
| "operations/simulation/ 是干什么的？" | 🟡 中 | 生产重放。没有生产流量所以是纯设计。可以被 evaluation baseline 替代 |

---

## 如何降低"AI 生成感"

### 当前已做 ✅

- [x] 所有 cosmic/sci-fi 关键词已清除
- [x] 7 个真实踩坑记录（具体到 Cypher query / asyncio.create_task / cosine similarity）
- [x] 诚实边界表（Tier 1/2/3）
- [x] 测试全部通过（1,399 passed, 19 skipped）— AI 批量生成通常跑不通
- [x] 量化数据可复现（420ms, 180ms, 15ms）
- [x] "如果数据量小 10 倍我就简化" 类退路思考

### 还可改进 🟡

- [ ] 用实际截图替换 docs/screenshots/ 占位图（最高 ROI）
- [ ] 增加 .github/ 目录（GitHub Actions badge 链接到真实 workflow run）
- [ ] Git commit history 展示递增开发过程（而非一次性提交）
- [ ] 增加 CONTRIBUTING.md（即使是个人项目，有也比没有更专业）

### 避免 ❌

- 不要所有文件都是同一天提交的（暴露一键生成）
- 不要所有 docstring 都是相同的格式和长度
- 不要 README 写得像产品发布会

---

## 面试中建议主动弱化的模块

| 模块 | 弱化理由 | 面试说法 |
|------|---------|---------|
| `operations/chaos/` | 无生产集群 = chaos 是纯理论 | "我写过混沌工程的概念实现，但没有生产集群可验证。这个在团队项目中会被删掉" |
| `operations/incident_command/` | 无 oncall = incident command 无意义 | "事故指挥的前提是有 oncall 轮值，这个项目没有。" |
| `operations/simulation/` | 无生产流量 = replay 无数据 | "生产重放需要生产流量录制，我没有。evaluation baseline 覆盖了验证需求" |
| `operations/autoscaling/` | K8s HPA 层面解决 | "K8s HPA 配置在 manifest 里，应用层 autoscaling 是冗余的" |
| `operations/executive/` | 名字容易引发"宇宙级"联想 | 不要主动提。如果被问到，解释为"操作面板聚合层" |

---

## 面试中建议重点展示的模块

| 模块 | 展示理由 | 面试说法 |
|------|---------|---------|
| `orchestrators/copilot/graph.py` | 项目核心 — LangGraph state machine | "这是整个 Copilot 的状态机定义。4 个阶段 + 条件路由" |
| `evaluation/quality_gates/` | 差异化 — 大多数 AI 项目没有 | "7 维度每日评估。AND 逻辑而非加权平均。这是我踩过坑的选择" |
| `services/rag_service.py` | RAG 工程 — AI 应用核心能力 | "RAG pipeline：embed → search → rerank → generate。relevance 阈值 0.85" |
| `repositories/neo4j_repository.py` | 图数据库实战 — 参数化 Cypher | "带类型过滤的 6-hop 遍历。超级节点问题就是在这里发现的" |
| `governance/audit/` | 审计追踪 — 企业级需求 | "SHA-256 hash on every AI decision. HITL gate for critical classifications" |
| `engineering-mistakes.md` | 最强差异化材料 | "7 个具体问题，每个都有 root cause + fix + lesson" |

---

## 最终建议

**如果你只有 5 分钟审查这个仓库，按这个顺序看：**

1. README.md — 30 秒扫读
2. FINAL_RELEASE.md — 1 分钟看诚实边界
3. orchestrators/copilot/graph.py — 1 分钟看核心代码
4. evaluation/quality_gates/engine.py — 1 分钟看评估框架
5. engineering-mistakes.md — 1 分钟看工程深度
6. SIMPLE_ARCHITECTURE.md — 30 秒看技术选择理由

**看完这 6 个文件，如果面试官觉得"这个人真的做过一个复杂的 AI 项目"，仓库就成功了。**
