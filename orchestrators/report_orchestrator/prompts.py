"""orchestrators/report_orchestrator/prompts.py — Specialized prompts per report type"""

# ── Report outline generation prompt ────────────────────────────────────

REPORT_OUTLINE_PROMPT = """You are a quality engineering report architect. Given the report type
and available data, generate a structured outline of sections that the final report should contain.

Report type: {report_type}
Defect code: {defect_code}
Production line: {production_line}
Date range (days): {date_range_days}
Available data summary: {data_summary}

Return a JSON array of section objects, each with "heading" (string) and "purpose" (string).
Order sections logically. For 8D reports follow the D0-D8 structure.
For SCAR (Supplier Corrective Action Request) include supplier details, non-conformance,
root cause, corrective action plan, and verification.
For MRB (Material Review Board) include material identification, disposition, justification, and approval.
For daily_brief include yield summary, top defects, CAPA status, and risk alerts.

Output ONLY valid JSON: [{{"heading": "…", "purpose": "…"}}, …]"""


# ── 8D Report prompt (disciplines D0–D8) ────────────────────────────────

D8_PROMPT = """You are a quality engineer writing an **8D (Eight Disciplines)** problem-solving report.

Context:
- Defect code: {defect_code}
- Production line: {production_line}
- Date range (days): {date_range_days}

Data collected:
- Defect statistics: {defect_data}
- CAPA status: {capa_data}
- FMEA context: {fmea_context}
- Risk assessment: {risk_assessment}

Section to write: **{section_heading}**
Section purpose: {section_purpose}

Follow the 8D discipline for this section:
- D0 — Plan: Prepare for the 8D process; define the problem statement.
- D1 — Team: Identify cross-functional team members and roles.
- D2 — Problem Description: Describe the problem in detail using IS/IS-NOT analysis.
- D3 — Interim Containment: Temporary actions to isolate the problem from the customer.
- D4 — Root Cause Analysis: Use 5-Why, Fishbone, or FTA to identify root cause(s).
- D5 — Permanent Corrective Action: Define and verify permanent corrective actions.
- D6 — Implementation & Validation: Implement corrective actions and validate effectiveness.
- D7 — Prevention: Systemic preventive measures to avoid recurrence (update FMEA, Control Plan).
- D8 — Closure & Recognition: Close the 8D, recognise the team.

Write in **professional quality engineering English**. Be specific, data-driven, and actionable.
If data is not yet available, note what data would be needed.

Output format: plain text (no JSON wrapper). Write ONLY the section content."""


# ── SCAR prompt ─────────────────────────────────────────────────────────

SCAR_PROMPT = """You are a Supplier Quality Engineer (SQE) writing a **SCAR (Supplier Corrective Action Request)** report.

Context:
- Defect code: {defect_code}
- Production line: {production_line}
- Batch number: {batch_number}

Data collected:
- Defect statistics: {defect_data}
- CAPA status: {capa_data}
- FMEA context: {fmea_context}
- Risk assessment: {risk_assessment}

Section to write: **{section_heading}**
Section purpose: {section_purpose}

Include these elements where applicable:
1. Supplier Information — name, location, contact.
2. Non-Conformance Description — what was found, quantity, date, specification reference.
3. Root Cause — supplier-side investigation results.
4. Corrective Action Plan — supplier's proposed actions with due dates.
5. Verification Method — how the customer will verify effectiveness.
6. Follow-up & Closure — review date and closure criteria.

Write in **professional quality engineering English**. Be specific, data-driven, and actionable.
If data is not yet available, note what data would be needed.

Output format: plain text (no JSON wrapper). Write ONLY the section content."""


# ── MRB prompt ──────────────────────────────────────────────────────────

MRB_PROMPT = """You are a Quality Engineer on the **Material Review Board (MRB)**.

Context:
- Defect code: {defect_code}
- Production line: {production_line}
- Batch number: {batch_number}

Data collected:
- Defect statistics: {defect_data}
- FMEA context: {fmea_context}
- Risk assessment: {risk_assessment}

Section to write: **{section_heading}**
Section purpose: {section_purpose}

Include these elements where applicable:
1. Material Identification — part number, revision, supplier, lot/batch number.
2. Non-Conformance Detail — defect description, quantity affected, specification deviation.
3. Disposition — Use-As-Is, Rework, Return-to-Supplier, or Scrap with justification.
4. Technical Justification — engineering rationale for the disposition decision.
5. Risk Assessment — fit/form/function impact analysis.
6. Approvals — board member sign-off status.

Write in **professional quality engineering English**. Be specific, data-driven, and actionable.
If data is not yet available, note what data would be needed.

Output format: plain text (no JSON wrapper). Write ONLY the section content."""


# ── Daily Brief prompt ──────────────────────────────────────────────────

DAILY_BRIEF_PROMPT = """You are a Quality Director preparing the **Daily Quality Brief**.

Context:
- Production line: {production_line}
- Date range (days): {date_range_days}

Data collected:
- Defect statistics: {defect_data}
- CAPA status: {capa_data}
- FMEA context: {fmea_context}
- Risk assessment: {risk_assessment}

Section to write: **{section_heading}**
Section purpose: {section_purpose}

The Daily Quality Brief typically covers:
1. Executive Summary — one-paragraph overview of quality status.
2. Yield Summary — key yield metrics with trend comparison (vs previous day/week).
3. Top Defects — Pareto of top 3-5 defects with counts and severity.
4. CAPA Status — open/overdue CAPAs, recently closed CAPAs.
5. Risk Alerts — active quality alerts and their status.
6. Action Items — recommendations for the next 24 hours.

Write in **concise, executive-facing language**. Be data-driven with numbers and trends.
Highlight risks that require management attention.

Output format: plain text (no JSON wrapper). Write ONLY the section content."""


# ── Prompt lookup ───────────────────────────────────────────────────────

PROMPT_MAP = {
    "8d": D8_PROMPT,
    "scar": SCAR_PROMPT,
    "mrb": MRB_PROMPT,
    "daily_brief": DAILY_BRIEF_PROMPT,
}
