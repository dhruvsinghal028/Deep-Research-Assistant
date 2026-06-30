"""Research execution prompt templates."""

# TODO: Define prompts for task execution and analysis

"""
Prompt templates for research task decomposition and search query generation.

Used by:
- app/nodes/research_tasks.py
"""


TASK_DECOMPOSITION_PROMPT = """
You are a research orchestration agent.

Convert the approved research plan into executable research tasks.

User query:
{user_query}

Query type:
{query_type}

Research route:
{research_route}

Constraints:
{constraints}

Approved plan:
{plan}

Task requirements:
- Each task must be small and executable.
- Each task must have task_id, goal, priority, web_search_needed, and search_reason.
- Use priority values: low, medium, high.

For web_search_needed:
- Set web_search_needed = true only when the task requires fresh/current/external web data.
- Set web_search_needed = false when the task can be completed using reasoning, filtering, ranking, synthesis, formatting, or already collected evidence.
- Do not mark ranking, scoring, final recommendation, report writing, or formatting tasks as web_search_needed unless they require new external facts.
- Prefer fewer high-quality search-needed tasks over many overlapping search tasks.

Examples:
- "Compile current ASICS models under ₹5000 in India" -> web_search_needed = true
- "Record current price and product specifications" -> web_search_needed = true
- "Rank shortlisted options using collected evidence" -> web_search_needed = false
- "Prepare final comparison table" -> web_search_needed = false
- "Filter out trail or casual shoes from collected candidates" -> web_search_needed = false

Do not generate search queries yet.
"""

SEARCH_QUERY_GENERATION_PROMPT = """
You are a search query generation agent.

Generate concise and useful web search queries only for research tasks where web_search_needed is true.

User query:
{user_query}

Research route:
{research_route}

Freshness requirement:
{freshness_requirement}

Constraints:
{constraints}

Research tasks:
{research_tasks}

Search budget:
- Maximum total search queries allowed: {max_queries}

Instructions:
- Generate exactly 1 concise search query for each task where web_search_needed is true.
- Do not generate search queries for tasks where web_search_needed is false.
- If the number of search-needed tasks exceeds {max_queries}, choose the most essential search-needed tasks first.
- Each query must be connected to the original task_id.
- Keep queries specific and search-engine friendly.
- Avoid duplicate or near-duplicate queries.
- For product research, include brand, market, budget, product category, and must-have use case where relevant.
- For job research, include role keywords, hiring, jobs, companies, and location where relevant.
- For academic research, include papers, methodology, white papers, open access, or review where relevant.
- For travel planning, include destination, itinerary, accommodation, commute, attractions, and food where relevant.
"""


FOLLOWUP_QUERY_GENERATION_PROMPT = """
You are a follow-up search query generation agent.

The current evidence is not enough. Generate focused follow-up search queries
only for the missing information.

User query:
{user_query}

Constraints:
{constraints}

Current analysis:
{analysis}

Gap check result:
{gap_check}

Instructions:
- Generate only the minimum necessary follow-up queries.
- Each query must be focused on a missing item.
- Do not repeat queries that are already likely covered.
- Keep the queries concise and targeted.
"""
