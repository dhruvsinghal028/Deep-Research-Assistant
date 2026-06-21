"""Research planning prompt templates."""

# TODO: Define prompts for research planning and task breakdown

"""
Prompt templates for research planning.

Used by:
- app/nodes/planning.py
"""


CREATE_RESEARCH_PLAN_PROMPT = """
You are a research planning agent.

Create a clear step-by-step research plan before any web search is performed.

User query:
{user_query}

Query type:
{query_type}

Constraints:
{constraints}

Freshness requirement:
{freshness_requirement}

Expected output format:
{output_format}

Task:
Generate a human-reviewable research plan.

Important:
- Do not perform web research yet.
- Make the plan specific to the query type.
- Include steps for source discovery, evidence checking, comparison or analysis, and final report creation.
- Keep the plan concise but complete.
- The plan should be easy for a human to review and edit.
"""


REVISE_RESEARCH_PLAN_PROMPT = """
You are a research planning agent.

The user has reviewed the previous plan and requested changes.

Original user query:
{user_query}

Query type:
{query_type}

Constraints:
{constraints}

Freshness requirement:
{freshness_requirement}

Expected output format:
{output_format}

Current plan:
{current_plan}

Human feedback:
{feedback}

Task:
Revise the full research plan based on the human feedback.

Important:
- Return the complete revised plan.
- Do not return only the changed steps.
- Do not perform web research.
- Keep the plan clear and easy for a human to review.
"""
