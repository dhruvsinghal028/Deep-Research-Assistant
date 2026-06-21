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
- Each task must have task_id, goal, and priority.
- Use priority values: low, medium, high.
- Do not generate search queries yet.
"""


SEARCH_QUERY_GENERATION_PROMPT = """
You are a search query generation agent.

Generate concise and useful web search queries for the research tasks.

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

Instructions:
- Generate 1 to 2 search queries per important task.
- Each query must be connected to a task_id.
- Keep queries specific and search-engine friendly.
- For product research, include location, budget, and must-have features where relevant.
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
