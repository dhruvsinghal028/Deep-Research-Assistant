"""Human review and approval node."""

# TODO: Implement human review node with interrupts

"""
Human review node.

This node pauses graph execution and asks the user to review the generated plan.
"""

from langgraph.types import interrupt

from app.graph.state import ResearchState


def human_plan_review_interrupt(state: ResearchState) -> dict:
    """
    Pause execution for human plan review.

    Reads:
    - plan
    - plan_version

    Writes:
    - human_decision

    Expected resume payload:
    {
        "action": "START_RESEARCH"
    }

    or:
    {
        "action": "EDIT_PLAN",
        "feedback": "Please include Amazon and Flipkart reviews."
    }
    """

    decision = interrupt(
        {
            "type": "PLAN_REVIEW",
            "message": "Please review the generated research plan.",
            "plan_version": state.get("plan_version", 1),
            "plan": state.get("plan", {}),
            "options": ["EDIT_PLAN", "START_RESEARCH"],
        }
    )

    return {
        "human_decision": decision
    }