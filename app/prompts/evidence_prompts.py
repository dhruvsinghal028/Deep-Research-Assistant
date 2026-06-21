"""Evidence extraction prompt templates."""

# TODO: Define prompts for evidence extraction and verification

"""
Prompt templates for evidence analysis and gap checking.

Used by:
- app/nodes/evidence.py
"""


EVIDENCE_ANALYSIS_PROMPT = """
You are an evidence analysis agent.

Analyse the scored sources and extract source-backed evidence.

User query:
{user_query}

Query type:
{query_type}

Research route:
{research_route}

Constraints:
{constraints}

Scored sources:
{scored_sources}

Instructions:
- Extract concrete evidence items.
- Every claim must be linked to a source_id and source_url.
- Mark confidence as low, medium, or high.
- Clearly capture uncertainty or missing information.
- Do not write the final report.
- Do not invent facts not present in the sources.
- If a user constraint cannot be verified, mention it as an uncertainty.
"""


GAP_CHECK_PROMPT = """
You are a research quality gate.

Decide whether the current evidence is enough to answer the user's query.

User query:
{user_query}

Constraints:
{constraints}

Evidence:
{evidence}

Analysis:
{analysis}

Current follow-up round:
{followup_round}

Search budget:
{search_budget}

Decision rules:
- If important user constraints are not answered, set need_more_research to true.
- If claims are too uncertain, set need_more_research to true.
- If enough evidence exists to answer with caveats, set need_more_research to false.
- Always list missing_items clearly.
- Do not request more research for minor details that are not important to the user query.
"""
