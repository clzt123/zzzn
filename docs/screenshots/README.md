# Screenshots Checklist

Replace each placeholder image with an actual screenshot from the running application.

## How to Capture

```bash
# Start all services
docker compose up -d

# Wait for healthy state
docker compose ps

# Open frontend
# http://localhost:3000

# Use browser DevTools or screenshot tool to capture each screen
```

## Required Screenshots (6)

### 1. Dashboard (`dashboard.png`)
- **What to show:** Main quality dashboard with live inspection feed, confidence distribution chart, recent defects table
- **Key visible elements:** SSE connection indicator (green), real-time defect cards, agent status panel
- **Size:** 1200×700

### 2. Copilot Chat (`copilot-chat.png`)
- **What to show:** Chat interface with a completed defect analysis
- **Key visible elements:** User input box, AI response with classification result, confidence score, RAG context references
- **Example query:** "Analyze this inspection: Surface roughness Ra 0.82 on PN-2026-05421 at CNC-LATHE-03"
- **Size:** 800×600

### 3. RCA Graph (`rca-graph.png`)
- **What to show:** Neo4j causal graph visualization or RCA results page showing the causal chain
- **Key visible elements:** Node chain (Defect → Machine → Process → Material → Root Cause), evidence per hop, traversal time
- **Size:** 1200×700

### 4. Agent Workflow (`agent-workflow.png`)
- **What to show:** LangGraph state machine trace or a diagram showing the agent pipeline
- **Alternative:** VS Code screenshot of `orchestrators/copilot/graph.py` with state machine definition visible
- **Size:** 1000×600

### 5. Evaluation Metrics (`evaluation.png`)
- **What to show:** 7-dimension quality gate results, all green/pass
- **Key visible elements:** Per-dimension scores, overall gate status, drift trend line
- **Size:** 1000×600

### 6. Human Approval Flow (`human-approval.png`)
- **What to show:** A pending human review item with approve/reject buttons
- **Alternative:** Governance audit trail view showing decision lineage
- **Size:** 800×500

## Optional (Nice to Have)

- Grafana dashboard panel (`grafana.png`)
- DevTools Network tab showing SSE EventSource (`sse-devtools.png`)
- Neo4j Browser with a Cypher query result (`neo4j-browser.png`)

---

**Note:** These screenshots are the single highest-ROI improvement for interview readiness. A 30-second visual walkthrough beats 10 minutes of verbal explanation.
