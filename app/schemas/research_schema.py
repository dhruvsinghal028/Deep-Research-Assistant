"""
Pydantic schemas for research tasks and search queries.

These schemas are used after the plan is approved by the human.
"""

from typing import Literal

from pydantic import BaseModel, Field

class ResearchTask(BaseModel):
    """
    A small executable research task derived from the approved plan.
    """

    task_id: str = Field(
        description="Unique identifier for the research task, such as T1."
    )

    goal: str = Field(
        description="The specific research goal for this task."
    )

    priority: Literal["low", "medium", "high"] = Field(
        description="Priority level of the task."
    )

    web_search_needed: bool = Field(
        description=(
            "Whether this task requires fresh or external web data. "
            "Set to false for reasoning, filtering, ranking, synthesis, or formatting tasks."
        )
    )

    search_reason: str | None = Field(
        default=None,
        description="Brief reason explaining why web search is or is not needed."
    )

class ResearchTaskList(BaseModel):
    """
    Collection of research tasks.
    """

    tasks: list[ResearchTask] = Field(
        description="List of executable research tasks."
    )


class SearchQuery(BaseModel):
    """
    A web search query generated for a research task.
    """

    task_id: str = Field(
        description="The research task this query belongs to."
    )

    query: str = Field(
        description="The actual web search query."
    )

    purpose: str = Field(
        description="Why this query is being searched."
    )


class SearchQueryList(BaseModel):
    """
    Collection of search queries.
    """

    queries: list[SearchQuery] = Field(
        description="List of web search queries."
    )
