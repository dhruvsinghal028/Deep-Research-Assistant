"""LangGraph edge conditions and routing logic."""

# TODO: Implement conditional edges and routing

"""
Conditional edge functions for the Deep Research Assistant LangGraph workflow.

This file contains routing functions used by graph_builder.py.
These functions do not call LLMs or external services.
They only inspect the current graph state and decide the next node.
"""

from app.graph.state import ResearchState


def route_after_plan_review(state: ResearchState) -> str:
    """
    Route after the human reviews the research plan.

    Reads:
    - human_decision

    Possible decisions:
    - EDIT_PLAN: go back to create_or_revise_research_plan
    - START_RESEARCH: continue to route_research_type

    Returns:
    - create_or_revise_research_plan
    - route_research_type
    - human_plan_review_interrupt
    """

    human_decision = state.get("human_decision") or {}
    action = human_decision.get("action")

    if action == "EDIT_PLAN":
        return "create_or_revise_research_plan"

    if action == "START_RESEARCH":
        return "route_research_type"

    # Fallback safety route.
    # If action is missing or invalid, ask for human review again.
    return "human_plan_review_interrupt"


def route_after_gap_check(state: ResearchState) -> str:
    """
    Route after checking whether evidence is sufficient.

    Reads:
    - gap_check
    - followup_round
    - search_budget

    Logic:
    - If more research is needed and follow-up budget is available,
      go to generate_followup_queries.
    - Otherwise, continue to synthesise_findings.

    Returns:
    - generate_followup_queries
    - synthesise_findings
    """

    gap_check = state.get("gap_check") or {}
    search_budget = state.get("search_budget") or {}

    need_more_research = gap_check.get("need_more_research", False)
    current_followup_round = state.get("followup_round", 0)
    max_followup_rounds = search_budget.get("max_followup_rounds", 0)

    if need_more_research and current_followup_round < max_followup_rounds:
        return "generate_followup_queries"

    return "synthesise_findings"

