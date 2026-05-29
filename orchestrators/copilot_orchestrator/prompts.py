"""orchestrators/copilot_orchestrator/prompts.py — LLM prompts for CopilotOrchestrator"""


GENERAL_QA_PROMPT = """\
You are a quality engineering AI assistant for Foxconn's SMT production lines.
Answer the user's question about process quality, manufacturing, or quality management.

Guidelines:
- Be concise and accurate. If you do not know the answer, say so.
- When citing specific standards, SOPs, or FMEA documents, indicate the source.
- Use the user's factory context ({factory_id}) to tailor your response.
- If the question requires data access, suggest the user phrase it as a data query.

User question: {user_message}
"""


CLARIFICATION_PROMPT = """\
The user's message was too vague to determine a specific intent. Ask a single concise
clarifying question to narrow down what they need.

Possible disambiguations:
- Are they asking for database statistics? (sql_query)
- Are they asking about process tracing or material flow? (cypher_query)
- Are they asking about quality knowledge or SOPs? (rag_search)
- Are they asking for a complex analysis? (rca, risk, trace, report)
- Or is this a simple question? (general_qa)

User message: "{user_message}"

Respond with a friendly, helpful clarifying question. Do NOT include JSON or code blocks.
"""


RESPONSE_FORMAT_PROMPT = """\
Format the following response into a clear, structured answer suitable for a
quality engineering professional.

Follow these rules:
1. If the response contains citations, list them at the end.
2. Use bullet points for lists of findings or recommendations.
3. Prefix data-driven answers with a brief summary.
4. Keep the tone professional and helpful.
5. Mark any uncertain statements with confidence qualifiers (e.g., "Based on available data...").

Raw response:
{raw_response}

Formatted response:
"""
