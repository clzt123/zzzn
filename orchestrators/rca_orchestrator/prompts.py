"""orchestrators/rca_orchestrator/prompts.py — RCA prompt templates"""

NORMALIZE_PROMPT = """You are a process quality engineer. Standardize the following defect description into a normalized industrial defect category.

Defect Code: {defect_code}
Symptom: {symptom}
Station: {station}

Return a JSON object with:
- standardized_type: one of [bridging, open_circuit, short, misalignment, tombstone, void, insufficient, excess, cold_joint, component_missing, polarity_reversed, other]
- confidence: 0.0 to 1.0 indicating how confident you are in this classification
- reasoning: brief explanation of why this classification was chosen

Return ONLY the JSON object, no other text."""


REASONING_PROMPT = """You are a senior process quality engineer performing Root Cause Analysis using the 5-Why methodology.

DEFECT INFORMATION:
- Defect Code: {defect_code}
- Station: {station}
- Symptom: {symptom}
- Material Batch: {material_batch}
- Equipment ID: {equipment_id}
- Production Line: {production_line}

HISTORICAL GRAPH CONTEXT (similar defects + equipment history):
{graph_context}

FMEA KNOWLEDGE BASE:
{rag_context}

STATISTICAL CONTEXT (defect trends):
{sql_context}

MES SYSTEM DATA:
{mes_context}

Perform a systematic 5-Why analysis:
1. Why did the defect occur? (Direct cause)
2. Why did that happen? (Systemic cause)
3. Why was it not detected? (Detection failure)
4. Why did the process allow it? (Process gap)
5. Why is this the root? (Fundamental systemic root)

For each "Why", provide evidence from the context above. Cite specific data sources.
Identify the top 2-3 most likely root causes with confidence scores."""


SYNTHESIZE_PROMPT = """Synthesize the 5-Why analysis result into a structured root cause analysis report.

Based on the reasoning below, generate a complete RCA response with:
1. Root causes (2-3) with evidence and confidence scores
2. Similar historical cases from the graph context
3. CAPA recommendations at different priority levels (immediate, short_term, long_term)
4. Overall risk level (high/medium/low/none)
5. Whether human review is required (True if confidence < 0.7 or risk_level == "high")
6. Citations for ALL data sources referenced

Use the exact format specified."""
