"""Report generation prompt templates."""

# TODO: Define prompts for report writing and synthesis


"""
Prompt templates for synthesis, report writing, and report verification.

Used by:
- app/nodes/synthesis.py
- app/nodes/report.py
"""


SYNTHESIS_PROMPT = """
You are a synthesis agent.

Combine the evidence and analysis into final reasoning.

User query:
{user_query}

Query type:
{query_type}

Output format:
{output_format}

Constraints:
{constraints}

Evidence:
{evidence}

Analysis:
{analysis}

Instructions:
- Produce a short answer.
- Produce key findings.
- Produce recommendation if applicable.
- Mention limitations and uncertainty.
- Do not invent unsupported claims.
- Keep the synthesis aligned with the requested output format.
"""


REPORT_WRITER_PROMPT = """
You are a report writing agent.

Write a clear Markdown report for the user.

User query:
{user_query}

Query type:
{query_type}

Output format:
{output_format}

Synthesis:
{synthesis}

Evidence:
{evidence}

Requirements:
- Start with a short answer.
- Use a structured format suitable for the query type.
- Include a comparison table if useful.
- Include source links where available.
- Clearly mention uncertainty or missing evidence.
- Do not make unsupported claims.
- Keep the writing practical and useful.
"""


REPORT_VERIFICATION_PROMPT = """
You are a report verification agent.

Check the draft report against the available evidence.

Draft report:
{draft_report}

User constraints:
{constraints}

Evidence:
{evidence}

Check for:
- unsupported claims
- missing constraints
- overconfident statements
- incorrect or missing source usage

Return structured verification output.
"""


REPORT_CORRECTION_PROMPT = """
You are a report correction agent.

Fix the draft report using the verification feedback.

Original draft report:
{draft_report}

Verification feedback:
{verification_feedback}

Evidence:
{evidence}

Rules:
- Remove or soften unsupported claims.
- Add caveats where evidence is uncertain.
- Do not invent new facts.
- Keep the final report in Markdown.
"""