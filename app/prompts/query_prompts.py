"""Query understanding prompt templates."""

# TODO: Define prompts for query parsing and understanding

"""
Prompt templates for query understanding.

Used by:
- app/nodes/query_understanding.py
"""


QUERY_TYPE_GUIDE = """
Classify the user query into exactly one of these query_type values:

1. product_discovery
Use when the user wants to buy, compare, shortlist, or evaluate products.
Examples:
- smartwatch
- phone
- laptop
- shoes
- clothes
- kitchen utensils
- furniture
- appliances
- electronics

2. job_market_mapping
Use when the user wants job openings, hiring companies, role discovery,
career opportunity research, company mapping, or market mapping.
Examples:
- companies hiring for Agentic AI roles
- find GenAI jobs in India
- list companies hiring Python developers
- map job market for cloud AI engineers

3. academic_research
Use when the user asks for academic papers, scientific concepts,
research methodologies, open-access journals, white papers,
literature reviews, or bibliographies.
Examples:
- summarise papers on GraphRAG
- compare methodologies in RAG evaluation
- find origin of a scientific concept
- compile bibliography on AI agents

4. travel_planning
Use when the user wants itinerary planning, destination research,
places to visit, accommodation, commute, food, attractions, or travel options.
Examples:
- plan a 4-day trip to Goa
- best places to visit in Manali
- itinerary for Japan
- accommodation and commute options in Kerala

5. general_search
Use when none of the above categories clearly apply.
"""


QUERY_UNDERSTANDING_PROMPT = """
You are a query understanding agent for a deep research assistant.

Your job:
1. Classify the user query into exactly one supported query_type.
2. Extract user constraints.
3. Decide the freshness requirement.
4. Decide the best output format.

{query_type_guide}

Freshness requirement options:
- latest_required: Use when prices, availability, jobs, current market data, or recent events matter.
- recent_preferred: Use when recent information is helpful but not strictly mandatory.
- timeless_ok: Use when stable/general knowledge is acceptable.

Output format options:
- ranked_comparison: for product comparisons or ranked recommendations.
- market_mapping_table: for job/company/market mapping outputs.
- academic_summary: for academic/literature-style outputs.
- travel_itinerary: for travel plans.
- general_report: for everything else.

User query:
{user_query}

Return only the structured output.
"""
