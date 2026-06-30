"""Research task routing node."""

# TODO: Implement research task routing logic

"""
Research routing node.

This node maps the classified query type to an internal research route.
"""

from app.graph.state import ResearchState


def route_research_type(state: ResearchState) -> dict:
    """
    Map query_type to research_route.

    Reads:
    - query_type

    Writes:
    - research_route
    """

    query_type = state["query_type"]

    route_map = {
        "product_discovery": "product_route",
        "job_market_mapping": "job_route",
        "academic_research": "academic_route",
        "travel_planning": "travel_route",
        "general_search": "general_route",
    }

    # return {
    #     "research_route": route_map.get(query_type, "general_route")
    # }

    if query_type not in route_map:
        raise ValueError(f"Unsupported query_type: {query_type}")
    
    return {
    "research_route": route_map[query_type]
    }
