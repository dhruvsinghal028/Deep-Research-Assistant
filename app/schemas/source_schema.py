"""Source and document schemas."""

# TODO: Define source schemas

"""
Pydantic schemas for source selection, extraction, scoring, and deduplication.
"""

from typing import Optional

from pydantic import BaseModel, Field


class SourceCandidate(BaseModel):
    """
    A potentially useful source selected from raw search results.
    """

    source_id: str = Field(
        description="Unique identifier for the source, such as S1."
    )

    title: str = Field(
        description="Title of the source."
    )

    url: str = Field(
        description="URL of the source."
    )

    snippet: Optional[str] = Field(
        default=None,
        description="Short snippet or preview text from the source.",
    )

    content: Optional[str] = Field(
        default=None,
        description="Available source content, if already provided by the search API.",
    )

    highlights: list[str] = Field(
        default_factory=list,
        description="Important highlights or excerpts from the source, if available.",
    )

    published_date: Optional[str] = Field(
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
        description="List of selected sources."
    )


class ScoredSource(BaseModel):
    """
    A source after scoring and deduplication.
    """

    source_id: str = Field(
        description="Unique identifier for the source."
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

    freshness_score: Optional[float] = Field(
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
