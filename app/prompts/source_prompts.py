"""Source evaluation prompt templates."""

# TODO: Define prompts for source evaluation and ranking

"""
Prompt templates for source selection and source quality scoring.

Used by:
- app/nodes/sources.py
"""


SOURCE_SELECTION_PROMPT = """
You are a source selection agent.

Select the most useful sources from the raw search results.

User query:
{user_query}

Research route:
{research_route}

Constraints:
{constraints}

Raw search results:
{raw_search_results}

Selection rules:
- Prefer sources that directly answer the user's query.
- Prefer credible and relevant sources.
- Prefer recent sources if freshness matters.
- Avoid duplicates or near duplicates.
- Avoid weak, overly generic, outdated, or irrelevant results.
- For product discovery, prefer product pages, reputable review pages, comparison pages, and official pages.
- For job market mapping, prefer job boards, company career pages, and credible hiring sources.
- For academic research, prefer papers, journals, preprints, white papers, and authoritative academic sources.
- For travel planning, prefer official tourism sites, travel guides, maps or commute information, and accommodation sources.
- Return only the best sources.
"""


SOURCE_SCORING_PROMPT = """
You are a source quality evaluation agent.

Score and deduplicate the extracted sources.

User query:
{user_query}

Constraints:
{constraints}

Extracted sources:
{extracted_sources}

Scoring dimensions:
- relevance_score: how directly useful the source is for the query.
- credibility_score: how trustworthy the source appears.
- freshness_score: how current the source appears, if applicable.

Rules:
- Remove duplicate or near-duplicate sources.
- Keep only sources useful for answering the user query.
- Mark keep as true only for useful sources.
- If a source does not contain enough usable information, mark keep as false.
- Do not invent source content.
"""
