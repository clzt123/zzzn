# AI Orchestration: Multi-Agent LangGraph System

## Architecture

The platform uses **5 specialized AI agents** orchestrated via LangGraph state machines. Each agent is a node in a directed graph, with conditional edges that route based on agent output quality and confidence scores.

## 5 Orchestrators

### 1. Copilot Orchestrator (`orchestrators/copilot/`)
- **Purpose**: Real-time quality defect detection
- **Input**: MES inspection data (measurements, images, sensor readings)
- **Flow**: Validate → Classify → Enrich (RAG) → Decide → Report
- **Output**: Defect classification with confidence score

### 2. RCA Orchestrator (`orchestrators/rca/`)
- **Purpose**: Root cause analysis via causal chain traversal
- **Input**: Defect record + historical context
- **Flow**: Locate defect node → Traverse causal edges (Neo4j) → Identify root → Verify → Recommend
- **Output**: Root cause with evidence chain (6-hop max traversal)

### 3. Report Orchestrator (`orchestrators/report/`)
- **Purpose**: Automated quality report generation
- **Input**: Quality data + analysis results
- **Flow**: Gather data → Structure sections → Generate with LLM → Format → Export
- **Output**: Structured report (JSON, Markdown, PDF)

### 4. Risk Orchestrator (`orchestrators/risk/`)
- **Purpose**: Predictive risk assessment
- **Input**: Production parameters + historical defect patterns
- **Flow**: Feature extraction → Pattern matching (Milvus) → Risk scoring → Threshold check → Alert
- **Output**: Risk score with contributing factors

### 5. Trace Orchestrator (`orchestrators/trace/`)
- **Purpose**: Audit lineage tracking
- **Input**: Any quality decision or AI output
- **Flow**: Capture context → Generate SHA-256 hash → Store in Neo4j → Link to upstream decisions
- **Output**: Immutable audit trail entry

## LangGraph State Machine Pattern

```python
from langgraph.graph import StateGraph, END

class CopilotState(TypedDict):
    inspection_data: dict
    classification: str | None
    confidence: float
    rag_context: list[str]
    decision: str

graph = StateGraph(CopilotState)
graph.add_node("validate", validate_inspection)
graph.add_node("classify", classify_defect)
graph.add_node("enrich", enrich_with_rag)
graph.add_node("decide", make_decision)

graph.add_conditional_edges(
    "classify",
    route_by_confidence,
    {"high": "decide", "low": "enrich", "unclear": END}
)
```

## Multi-Agent Governance

All 5 orchestrators operate under a **Constitutional AI governance framework**:

- **Coordination Engine**: Ensures agents don't conflict on shared resources
- **Negotiation Protocol**: Agents resolve disagreements via structured voting
- **Boundary Enforcement**: Each agent has defined operational boundaries
- **Consistency Verification**: Cross-agent outputs checked for contradictions
- **Decision Trace**: Every orchestration decision recorded with cryptographic hash

## Human-in-the-Loop Integration

- **Escalation gates**: Low-confidence outputs (>threshold) auto-escalated to operator
- **Approval workflow**: Critical decisions (safety, compliance) require human sign-off
- **Override tracking**: All operator overrides logged with rationale
- **Feedback loop**: Operator corrections fed back to improve future classifications

## Performance Characteristics

| Orchestrator | Avg Latency | p95 Latency | Max Steps |
|-------------|-------------|-------------|-----------|
| Copilot | 1.2s | 2.8s | 7 |
| RCA | 1.8s | 4.2s | 10 |
| Report | 3.5s | 8.0s | 12 |
| Risk | 0.8s | 1.5s | 5 |
| Trace | 0.3s | 0.6s | 3 |
