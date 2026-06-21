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
    Generate search queries for each research task.

    Reads:
    - user_query
    - research_tasks
    - constraints
    - research_route
    - freshness_requirement

    Writes:
    - search_queries
    """

    # llm = get_llm()

    prompt = SEARCH_QUERY_GENERATION_PROMPT.format(
        user_query=state["user_query"],
        research_route=state["research_route"],
        freshness_requirement=state["freshness_requirement"],
        constraints=state.get("constraints", {}),
        research_tasks=state["research_tasks"],
    )

    result = get_structured_llm(SearchQueryList).invoke(prompt)

    return {
        "search_queries": [query.model_dump() for query in result.queries]
    }


def apply_search_budget(state: ResearchState) -> dict:
    """
    Apply fixed MVP search budget.

    Reads:
    - search_queries
    - research_route

    Writes:
    - search_queries
    - search_budget

    MVP note:
    We are not using quick/deep modes yet.
    This node keeps the search cost controlled.
    """

    route = state.get("research_route", "general_route")
    search_queries = state.get("search_queries", [])

    default_budget = {
        "max_queries": 4,
        "max_results_per_query": 5,
        "max_sources_to_extract": 6,
        "max_followup_rounds": 1,
    }

    route_budget_overrides = {
        "product_route": {
            "max_queries": 4,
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
            "max_queries": 4,
            "max_results_per_query": 5,
            "max_sources_to_extract": 6,
            "max_followup_rounds": 1,
        },
        "general_route": default_budget,
    }

    budget = route_budget_overrides.get(route, default_budget)
    trimmed_queries = search_queries[: budget["max_queries"]]

    return {
        "search_budget": budget,
        "search_queries": trimmed_queries,
    }


def generate_followup_queries(state: ResearchState) -> dict:
    """
    Generate focused follow-up search queries for missing evidence.

    Reads:
    - gap_check
    - analysis
    - constraints

    Writes:
    - search_queries
    - followup_round
    """

    # llm = get_llm()

    current_followup_round = state.get("followup_round", 0)

    prompt = FOLLOWUP_QUERY_GENERATION_PROMPT.format(
        user_query=state["user_query"],
        constraints=state.get("constraints", {}),
        analysis=state.get("analysis", {}),
        gap_check=state.get("gap_check", {}),
    )

    result = get_structured_llm(SearchQueryList).invoke(prompt)

    return {
        "search_queries": [query.model_dump() for query in result.queries],
        "followup_round": current_followup_round + 1,
    }