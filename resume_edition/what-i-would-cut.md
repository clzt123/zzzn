# What I Would Cut — If This Were a Team Project

> **展示工程判断力：不是所有写了的代码都值得保留。下面是在真实团队环境中会被删掉或简化的部分。**

---

## 会被删掉的 6 个模块

### 1. `operations/chaos/` — 混沌工程

**现在：** 23 个 Python 文件，包含 `chaos/replay/` 和 `chaos/federated/` 子包。

**为什么会被删：** 混沌工程在单实例 Docker Compose 环境中没有意义。没有生产集群，没有多区域，没有需要验证的故障恢复 — chaos testing 的前提条件（分布式系统 + 生产流量 + 可观测性基础设施）一个都不成立。

**替代方案：** 在单元测试中覆盖 failure mode（超时、连接失败、数据库不可用）。保留 circuit breaker + graceful degradation 代码。删除主动故障注入 + 联邦混沌引擎。

**可删除文件数：** ~20

---

### 2. `operations/simulation/` — 生产重放

**现在：** 22 个 Python 文件，包含 `reality_replay/` + `pilot/factory_integration/`。

**为什么会被删：** 生产重放（replay production traffic for verification）的前提是有生产流量可以录制。没有生产环境 = 没有流量可以重放。`pilot/factory_integration/` 在没有真实 MES 对接的情况下也是纯模拟。

**替代方案：** 保留 `evaluation/` 中的 baseline 数据集 + golden cases 测试。这已经覆盖了"验证 AI 输出质量"的需求。删除整个 simulation 顶层目录。

**可删除文件数：** ~22

---

### 3. `operations/incident_command/` — 事故指挥

**现在：** 12 个 Python 文件，事故响应 + 升级流程 + 指挥引擎。

**为什么会被删：** Incident command 是为有 oncall 轮值 + SLA + PagerDuty 集成的生产团队设计的。单人项目没有 oncall，没有事故需要指挥。

**替代方案：** 保留 `operations/self_healing/` 中的 auto-restart 逻辑。保留 `operations/degradation/` 中的 graceful degradation。删除整个 incident command 子包。

**可删除文件数：** ~12

---

### 4. `operations/autoscaling/` — 自动扩缩

**现在：** ~10 个 Python 文件，基于队列深度和 CPU 的自动扩缩策略。

**为什么会被删：** 自动扩缩在 K8s HPA 层面解决，不需要应用层实现。Celery autoscale 是配置项，不需要代码封装。

**替代方案：** 在 K8s manifest 中配置 HPA（resource limits + min/max replicas）。删除应用层 autoscaling 引擎。

**可删除文件数：** ~10

---

### 5. `operations/optimization/strategy/` — 策略优化

**现在：** ~12 个 Python 文件，包含 `scaling_strategist.py` 等策略引擎。

**为什么会被删：** 策略优化引擎在没有生产数据反馈循环的情况下是纯假设性设计。"优化"需要可测量的目标函数和生产环境的反馈 — 两者都不存在。

**替代方案：** 保留 `operations/optimization/prompt_optimizer.py`（如果有 prompt 优化逻辑）。保留 `operations/optimization/business_value/`（业务价值量化）。删除策略引擎。

**可删除文件数：** ~8

---

### 6. `governance/constitutional/ai/` 中过度复杂的校验

**现在：** ~12 个文件，多层 constitutional validation + principle checking。

**为什么会被删：** 在真实团队中，Agent 边界的 governance 用简单的 rule engine（JSON schema validation + pre/post conditions）就够用了。多层 constitutional principle checking 在没有合规要求（SOC2/ISO）的场景下是过度设计。

**替代方案：** 保留 `governance/audit/`（审计追踪）。保留 `governance/human_oversight/`（HITL gate）。简化 constitutional layer 为 rule-based validator（~3 files, not 12）。

**可删除文件数：** ~8

---

## 合计：可从 594 个 .py 文件减少 ~80 个

| 模块 | 当前 | 建议保留 | 可删除 |
|------|------|---------|--------|
| `operations/chaos/` | 23 | ~3 (circuit breaker + degradation) | ~20 |
| `operations/simulation/` | 22 | 0 (被 evaluation baseline 替代) | ~22 |
| `operations/incident_command/` | 12 | 0 (单人项目无 oncall) | ~12 |
| `operations/autoscaling/` | 10 | 0 (K8s HPA 替代) | ~10 |
| `operations/optimization/strategy/` | 12 | ~4 (prompt optimizer + business value) | ~8 |
| `governance/constitutional/` | 12 | ~4 (简化为 rule validator) | ~8 |
| **合计** | **91** | **~11** | **~80** |

---

## 为什么我没删

这是个人项目，目标是展示 AI 工程能力的 **breadth + depth**：

- **Breadth:** 我证明我知道 chaos engineering / incident command / autoscaling 这些概念怎么实现
- **Depth:** 但核心精力在 LangGraph + RAG + Neo4j + 评估框架 — 这些是有测试覆盖的真正深度

在团队项目中，这些模块会被 code review 拦下来，理由很简单：

> "我们没有生产环境，chaos testing 没有意义。删掉。"  
> "我们没有 oncall，incident command 不会有人用。删掉。"

**面试时如果被问到"为什么留这些"：**

> "这些模块展示了我对生产运维的理解 — 我知道混沌工程、自愈、降级这些概念。但我的核心投入在 AI 工程上：LangGraph 编排、RAG pipeline、评估框架。如果这是团队项目，我会主动提议删除 ~80 个不是当前阶段的文件，聚焦在能真正跑出价值的模块上。保留它们只是为了展示我知道这些东西的存在，而不是为了炫耀代码量。"

---

## 核心原则

1. **有生产环境才需要 chaos testing** — 没有 = 删
2. **有 oncall 才需要 incident command** — 没有 = 删
3. **有真实流量才需要 autoscaling** — 没有 = 删
4. **有合规要求才需要多层 constitutional AI** — 没有 = 简化
5. **没有生产数据就不需要 simulation/replay** — 被 evaluation baseline 替代

**展示工程判断力的方式不是写出所有东西，而是敢说"这些东西现在不需要"。**
