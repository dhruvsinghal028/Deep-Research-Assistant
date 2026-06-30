"""
Pydantic schemas for source selection, extraction, scoring, and deduplication.
"""

from pydantic import BaseModel, Field


class SourceCandidate(BaseModel):
    """
    A potentially useful source selected from raw search results.

    This schema is used by the source selection node.
    """

    source_id: str | None = Field(
        default=None,
        description=(
            "Optional unique identifier for the source, such as S1. "
            "If missing, the graph can generate one later."
        ),
    )

    task_id: str | None = Field(
        default=None,
        description=(
            "Primary task_id from the raw search result group that this source supports. "
            "Example: T1, T2, T3."
        ),
    )

    supported_task_ids: list[str] = Field(
        default_factory=list,
        description=(
            "List of task IDs this source can support. "
            "Use this when one source is useful for multiple research tasks."
        ),
    )

    title: str = Field(
        description="Title of the source."
    )

    url: str = Field(
        description="URL of the source."
    )

    snippet: str | None = Field(
        default=None,
        description="Short snippet or preview text from the source.",
    )

    content: str | None = Field(
        default=None,
        description="Available source content, if already provided by the search API.",
    )

    highlights: list[str] = Field(
        default_factory=list,
        description="Important highlights or excerpts from the source, if available.",
    )

    published_date: str | None = Field(
        default=None,
        description="Published or updated date of the source, if available.",
    )

    reason_selected: str = Field(
        description="Reason why this source was selected."
    )


class SourceSelectionList(BaseModel):
    """
    Collection of selected source candidates.
    """

    sources: list[SourceCandidate] = Field(
        description="List of selected evidence-ready source candidates."
    )


class ScoredSource(BaseModel):
    """
    A source after scoring and deduplication.

    This schema is used after selected sources are normalised into extracted_sources.
    """

    source_id: str = Field(
        description="Unique identifier for the source."
    )

    task_id: str | None = Field(
        default=None,
        description=(
            "Primary task_id this source supports, if available."
        ),
    )

    supported_task_ids: list[str] = Field(
        default_factory=list,
        description=(
            "List of task IDs this source supports, if available."
        ),
    )

    title: str = Field(
        description="Title of the source."
    )

    url: str = Field(
        description="URL of the source."
    )

    content: str = Field(
        description="Normalised source content used for evidence analysis."
    )

    relevance_score: float = Field(
        ge=0,
        le=1,
        description="Score from 0 to 1 representing relevance to the user query.",
    )

    credibility_score: float = Field(
        ge=0,
        le=1,
        description="Score from 0 to 1 representing source credibility.",
    )

    freshness_score: float | None = Field(
        default=None,
        ge=0,
        le=1,
        description="Optional score from 0 to 1 representing source freshness.",
    )

    keep: bool = Field(
        description="Whether this source should be kept for evidence analysis."
    )

    reason: str = Field(
        description="Reason for keeping or rejecting the source."
    )


class ScoredSourceList(BaseModel):
    """
    Collection of scored sources.
    """

    sources: list[ScoredSource] = Field(
        description="List of scored and deduplicated sources."
    )