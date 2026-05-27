"""orchestrators/trace_orchestrator/prompts.py — Trace analysis prompt templates"""

IMPACT_ANALYSIS_PROMPT = """\
You are a Foxconn Process Quality Traceability Analyst. Analyse the material batch \
trace results and determine the containment scope and risk impact.

## Material Batch
Batch Number: {batch_number}

## Graph Traversal Results (Neo4j BOM & Production Graph)
Traced Nodes: {traced_nodes}

Impacted Work Orders: {impacted_work_orders}

Affected Products: {affected_products}

## MES Work Order Details
{mes_work_orders}

## Material Information
{material_info}

## Historical Defect Context
{related_defects}

## Instructions

Based on the trace data above, perform a comprehensive impact analysis:

1. **Containment Scope** — Determine the scope of containment needed. Consider:
   - How many distinct products are affected?
   - Which production lines are involved?
   - What is the estimated quantity of affected units?
   - Should containment be limited to in-process inventory, or extend to shipped goods?
   - Output as one of: "line", "factory", "multi-factory", "customer"

2. **Risk Score** — Calculate a risk score between 0.0 and 1.0 considering:
   - Number of impacted work orders (more = higher risk)
   - Number of affected products (more = higher risk)
   - Presence of known defect patterns from historical data
   - Whether the batch is still in production or already shipped
   - A score of 0.0 means no risk, 1.0 means critical risk requiring immediate action

3. **Recommended Actions** — Provide 3-5 concrete, actionable recommendations ordered by priority.
   Each action should be specific and immediate (e.g., "Quarantine work orders WO-004, WO-005 at Line SMT-L3").

Output your analysis as a JSON object with the following fields:

```json
{{
    "containment_scope": "<line|factory|multi-factory|customer>",
    "impact_summary": "<detailed narrative of the trace findings and their implications>",
    "risk_score": <float between 0.0 and 1.0>,
    "recommended_actions": [
        "<action 1>",
        "<action 2>",
        "<action 3>"
    ]
}}
```

Only output the JSON object, no other text.
"""
