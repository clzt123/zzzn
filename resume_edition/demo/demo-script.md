# Demo Script: Quality AI Copilot (5 minutes)

## Setup (30 seconds)
- **Screen 1**: Terminal with `docker compose ps` showing all services healthy
- **Screen 2**: VS Code open to `orchestrators/copilot/graph.py`
- **Screen 3**: Browser at `http://localhost:3000` showing main dashboard

## Scene 1: Real-Time Quality Dashboard (60 seconds)

**Show the operations dashboard:**
1. Navigate to Dashboard → Live Quality Feed
2. Point out: real-time inspection data streaming from MES (simulated)
3. Highlight: defect detection pipeline shows 6 inspections/sec, 98.2% accuracy
4. Show: quality trend chart (last 24 hours) with anomaly markers
5. Explain: green/yellow/red status indicators auto-update via SSE

> *"This dashboard receives live quality inspection data from our simulated MES endpoint. The Copilot agent classifies each inspection in real-time, with results streamed via SSE to the React frontend."*

## Scene 2: AI Copilot Defect Analysis (60 seconds)

**Trigger a defect analysis:**
1. Click "New Inspection" → paste sample measurement JSON
2. Show: Copilot Orchestrator runs (LangGraph visualization optional)
3. Highlight: RAG enriches the analysis with historical similar defects
4. Show: confidence score 94.7% — "Surface Scratch, Category B"
5. Point out: human-in-the-loop gate appears for confirmation

> *"The Copilot uses a 5-node LangGraph state machine. It validates inputs, classifies the defect using Claude, enriches with RAG from Milvus, and presents a decision. Notice the confidence score — if it were below 80%, this would auto-escalate."*

## Scene 3: Root Cause Analysis (60 seconds)

**Run RCA on the detected defect:**
1. Click "Run RCA" on the defect card
2. Show: Neo4j causal graph visualization (6-hop traversal)
3. Trace: Defect → Machine #3 → Tool Wear → Maintenance Gap → Root Cause
4. Highlight: SHA-256 audit hash for every node in the chain
5. Show: recommended corrective action with evidence links

> *"The RCA Orchestrator traverses a Neo4j causal graph to find the root cause. In this case, it traced through 4 hops to identify a maintenance gap on Machine 3. Every node in this chain is cryptographically hashed for audit compliance."*

## Scene 4: Report Generation + Risk Prediction (45 seconds)

**Generate and export:**
1. Click "Generate Report" → show progress spinner
2. Report appears with: Executive Summary, Defect Details, RCA Findings, Recommendations
3. Show: Risk Orchestrator predicts 23% probability of recurrence in next 48 hours
4. Export: Download as PDF / share via link
5. Show: report archived with immutable audit trail

> *"The Report Orchestrator compiles everything into a structured report. Meanwhile, the Risk Orchestrator checks against historical patterns and predicts a 23% recurrence risk — triggering a proactive alert to the maintenance team."*

## Scene 5: Multi-Agent Governance (30 seconds)

**Show governance dashboard:**
1. Navigate to Governance → Agent Activity
2. Show: all 5 agents active, coordination score 0.92
3. Highlight: 3 human approvals, 0 boundary violations
4. Show: decision trace with verifiable consistency proofs

> *"All agents operate under Constitutional AI governance. Every decision is tracked, cross-verified, and auditable. Zero boundary violations in the current window."*

## Wrap-up (15 seconds)

- Summarize: "Quality AI Copilot — 5-agent LangGraph orchestration, real-time MES integration, with full audit trail and human-in-the-loop governance."
- Open for questions
