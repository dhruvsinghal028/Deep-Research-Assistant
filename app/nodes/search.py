"""Search execution node."""

# TODO: Implement search integration

"""
Web search node.

This node executes web search queries using the search service.
For MVP, the search service will call Exa.
"""

from app.graph.state import ResearchState
from app.services.search_service import search_web


def run_web_search(state: ResearchState) -> dict:
    """
    Run web search for generated search queries.

    Reads:
    - search_queries
    - search_budget
    - research_route

    Writes:
    - raw_search_results
    - cost_trace
    """

    search_queries = state.get("search_queries", [])
    search_budget = state.get("search_budget", {})
    research_route = state.get("research_route", "general_route")

    max_results_per_query = search_budget.get("max_results_per_query", 5)

    all_results = []

    for query_item in search_queries:
        query = query_item["query"]

        results = search_web(
            query=query,
            num_results=max_results_per_query,
            route=research_route,
        )

        all_results.append(
            {
                "task_id": query_item.get("task_id"),
                "query": query,
                "purpose": query_item.get("purpose", ""),
                "results": results,
            }
        )

    return {
        "raw_search_results": all_results,
        "cost_trace": [
            {
                "node": "run_web_search",
                "queries_used": len(search_queries),
                "results_per_query": max_results_per_query,
                "provider": "exa",
            }
        ],
    }