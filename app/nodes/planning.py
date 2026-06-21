"""Research planning node."""

# TODO: Implement research planning logic

"""
Planning node.

This node creates the first research plan or revises an existing plan
based on human feedback.
"""

from app.graph.state import ResearchState
from app.prompts.planning_prompts import (
    CREATE_RESEARCH_PLAN_PROMPT,
    REVISE_RESEARCH_PLAN_PROMPT,
)
from app.schemas.plan_schema import ResearchPlan
# from app.services.llm_service import get_llm
from app.services.llm_service import get_structured_llm


def create_or_revise_research_plan(state: ResearchState) -> dict:
    """
    Create or revise the research plan.

    Reads:
    - user_query
    - query_type
    - constraints
    - freshness_requirement
    - output_format
    - plan, if revising
    - human_decision, if revising

    Writes:
    - plan
    - plan_version
    - human_decision
    """

    # llm = get_llm()

    user_query = state["user_query"]
    query_type = state["query_type"]
    constraints = state.get("constraints", {})
    freshness_requirement = state.get("freshness_requirement", "recent_preferred")
    output_format = state.get("output_format", "general_report")

    human_decision = state.get("human_decision")
    current_plan = state.get("plan")
    current_plan_version = state.get("plan_version", 0)

    is_revision = (
        human_decision is not None
        and human_decision.get("action") == "EDIT_PLAN"
    )

    if is_revision:
        feedback = human_decision.get("feedback", "")

        prompt = REVISE_RESEARCH_PLAN_PROMPT.format(
            user_query=user_query,
            query_type=query_type,
            constraints=constraints,
            freshness_requirement=freshness_requirement,
            output_format=output_format,
            current_plan=current_plan,
            feedback=feedback,
        )
    else:
        prompt = CREATE_RESEARCH_PLAN_PROMPT.format(
            user_query=user_query,
            query_type=query_type,
            constraints=constraints,
            freshness_requirement=freshness_requirement,
            output_format=output_format,
        )

    # plan = llm.with_structured_output(ResearchPlan).invoke(prompt)
    plan = get_structured_llm(ResearchPlan).invoke(prompt)

    return {
        "plan": plan.model_dump(),
        "plan_version": current_plan_version + 1,
        "human_decision": None,
    }