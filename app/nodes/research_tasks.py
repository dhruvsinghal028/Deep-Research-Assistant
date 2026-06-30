"""Research execution tasks node."""

# TODO: Implement research task execution

"""
Research task and query generation nodes.

This file contains nodes for:
- decomposing the approved plan into tasks
- generating search queries
- applying search budget
- generating follow-up queries
"""

from app.graph.state import ResearchState
from app.prompts.research_prompts import (
    FOLLOWUP_QUERY_GENERATION_PROMPT,
    SEARCH_QUERY_GENERATION_PROMPT,
    TASK_DECOMPOSITION_PROMPT,
)
from app.schemas.research_schema import ResearchTaskList, SearchQueryList
# from app.services.llm_service import get_llm
from app.services.llm_service import get_structured_llm


def decompose_plan_into_tasks(state: ResearchState) -> dict:
    """
    Convert the approved plan into executable research tasks.

    Reads:
    - plan
    - query_type
    - constraints
    - research_route

    Writes:
    - research_tasks
    """

    # llm = get_llm()

    prompt = TASK_DECOMPOSITION_PROMPT.format(
        user_query=state["user_query"],
        query_type=state["query_type"],
        research_route=state["research_route"],
        constraints=state.get("constraints", {}),
        plan=state["plan"],
    )

    # result = llm.with_structured_output(ResearchTaskList).invoke(prompt)
    result = get_structured_llm(ResearchTaskList).invoke(prompt)

    return {
        "research_tasks": [task.model_dump() for task in result.tasks]
    }


def generate_search_queries(state: ResearchState) -> dict:
    """
    Generate search queries for tasks where web_search_needed is true.

    Reads:
    - user_query
    - research_tasks
    - constraints
    - research_route
    - freshness_requirement
    - search_budget

    Writes:
    - search_queries
    """

    max_queries = state.get("search_budget", {}).get("max_queries", 4)

    search_needed_tasks = [
        task
        for task in state.get("research_tasks", [])
        if task.get("web_search_needed") is True
    ]

    prompt = SEARCH_QUERY_GENERATION_PROMPT.format(
        user_query=state["user_query"],
        research_route=state["research_route"],
        freshness_requirement=state["freshness_requirement"],
        constraints=state.get("constraints", {}),
        research_tasks=search_needed_tasks,
        max_queries=max_queries,
    )

    result = get_structured_llm(SearchQueryList).invoke(prompt)

    queries = [query.model_dump() for query in result.queries]

    return {
        "search_queries": queries[:max_queries]
    }

def apply_search_budget(state: ResearchState) -> dict:
    """
    Apply fixed MVP search budget.

    Reads:
    - research_route

    Writes:
    - search_budget

    MVP note:
    This node sets the search budget before search queries are generated.
    The query generation node uses this budget to limit generated queries.
    """

    route = state.get("research_route", "general_route")

    default_budget = {
        "max_queries": 6,
        "max_results_per_query": 5,
        "max_sources_to_extract": 6,
        "max_followup_rounds": 1,
    }

    route_budget_overrides = {
        "product_route": {
            "max_queries": 6,
            "max_results_per_query": 5,
            "max_sources_to_extract": 6,
            "max_followup_rounds": 1,
        },
        "job_route": {
            "max_queries": 5,
            "max_results_per_query": 5,
            "max_sources_to_extract": 8,
            "max_followup_rounds": 1,
        },
        "academic_route": {
            "max_queries": 5,
            "max_results_per_query": 5,
            "max_sources_to_extract": 8,
            "max_followup_rounds": 1,
        },
        "travel_route": {
            "max_queries": 5,
            "max_results_per_query": 5,
            "max_sources_to_extract": 6,
            "max_followup_rounds": 1,
        },
        "general_route": default_budget,
    }

    budget = route_budget_overrides.get(route, default_budget)

    return {
        "search_budget": budget
    }

def generate_followup_queries(state: ResearchState) -> dict:
    """
    Generate focused follow-up search queries for missing evidence.

    Reads:
    - gap_check
    - analysis
    - constraints
    - search_budget

    Writes:
    - search_queries
    - followup_round
    """

    current_followup_round = state.get("followup_round", 0)

    max_queries = min(
        2,
        state.get("search_budget", {}).get("max_queries", 5),
    )

    prompt = FOLLOWUP_QUERY_GENERATION_PROMPT.format(
        user_query=state["user_query"],
        constraints=state.get("constraints", {}),
        analysis=state.get("analysis", {}),
        gap_check=state.get("gap_check", {}),
        max_queries=max_queries,
    )

    result = get_structured_llm(SearchQueryList).invoke(prompt)

    queries = [query.model_dump() for query in result.queries]

    return {
        "search_queries": queries[:max_queries],
        "followup_round": current_followup_round + 1,
    }