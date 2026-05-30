"""风险评估工作流的 LLM 提示词模板。

包含风险评估和告警生成两个阶段的提示词，用于分析缺陷趋势、
设备历史和 FMEA 知识，确定风险等级并生成结构化告警。
"""

RISK_ASSESSMENT_PROMPT = """\
You are a Foxconn Process Quality Risk Analyst. Assess the production quality \
risk for the given production line using the provided data.

## Production Line
{production_line}

## Defect Trend Data (SQL)
{defect_stats}

## Equipment Defect History (Graph)
{equipment_history}

## FMEA Knowledge Base Results (RAG)
{fmea_context}

## Instructions

Analyse the defect patterns, equipment history, and FMEA knowledge to determine \
the overall risk level. Consider:

1. **Defect frequency and trend** — Are defect counts increasing, stable, or \
   decreasing? Do recurring defects appear at specific stations?
2. **Equipment reliability** — Does the equipment history show repeated fault \
   patterns? Are there known maintenance gaps?
3. **FMEA severity** — What are the highest RPN (Risk Priority Numbers) in the \
   FMEA results? Do any known failure modes match current patterns?

Output your assessment as a JSON object with the following fields:

```json
{{
    "risk_level": "<high|medium|low|none>",
    "risk_assessment": "<detailed narrative explanation of why this risk level was assigned>",
    "probable_defects": ["<defect_type_1>", "<defect_type_2>"],
    "affected_lines": ["<line_id_1>", "<line_id_2>"],
    "cpk_value": <float|null>,
    "spc_in_control": <true|false>
}}
```

Only output the JSON object, no other text.
"""

ALERT_GENERATION_PROMPT = """\
You are a Foxconn Process Quality Alert Generator. Based on the risk assessment \
below, generate structured alerts and preventive actions.

## Production Line
{production_line}

## Risk Assessment
Risk Level: {risk_level}
Assessment: {risk_assessment}
Probable Defects: {probable_defects}
Affected Lines: {affected_lines}
Cpk Value: {cpk_value}
SPC In Control: {spc_in_control}

## Instructions

Generate a list of RiskAlertItems and preventive actions. Each alert must:

1. Map to one of these alarm types: spc_alert, cpk_alert, repeat_defect, \
   batch_anomaly, equipment_fault
2. Have a severity of critical, major, or minor
3. Reference the specific production line
4. Include a clear, actionable suggested action

Preventive actions must be concrete steps the quality team can implement \
immediately.

Output your response as a JSON object with the following fields:

```json
{{
    "alerts": [
        {{
            "alarm_type": "<spc_alert|cpk_alert|repeat_defect|batch_anomaly|equipment_fault>",
            "severity": "<critical|major|minor>",
            "line": "<production_line_id>",
            "message": "<concise alert message>",
            "suggested_action": "<specific, actionable step>"
        }}
    ],
    "preventive_actions": [
        "<action_1>",
        "<action_2>"
    ]
}}
```

Only output the JSON object, no other text.
"""
