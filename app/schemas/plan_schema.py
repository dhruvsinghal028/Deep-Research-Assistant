"""Research plan schemas."""

# TODO: Define plan schemas

"""
Pydantic schemas for research planning.

These schemas define the structured output expected from the planning node.
"""

from pydantic import BaseModel, Field


class ResearchPlanStep(BaseModel):
    """
    A single step in the research plan.
    """

    step_id: int = Field(
        description="Sequential step number in the research plan."
    )

    title: str = Field(
        description="Short title of the research step."
    )

    description: str = Field(
        description="Clear explanation of what this step will do."
    )


class ResearchPlan(BaseModel):
    """
    Full research plan shown to the human for review.
    """

    title: str = Field(
        description="Human-readable title for the research plan."
    )

    steps: list[ResearchPlanStep] = Field(
        description="Ordered list of research plan steps."
    )
