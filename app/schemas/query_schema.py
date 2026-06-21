"""Query request and response schemas."""

# TODO: Define query schemas


"""
Pydantic schemas for query understanding.

These schemas define the structured output expected from the
query classification and constraint extraction node.
"""

from typing import Any, Literal

from pydantic import BaseModel, Field


class QueryUnderstanding(BaseModel):
    """
    Structured output for classifying the user's query.

    Used by node:
    - classify_query_and_extract_constraints
    """

    query_type: Literal[
        "product_discovery",
        "job_market_mapping",
        "academic_research",
        "travel_planning",
        "general_search",
    ] = Field(
        description="The classified research use case for the user query."
    )

    constraints: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Important requirements, filters, preferences, or constraints "
            "extracted from the user query."
        ),
    )

    freshness_requirement: Literal[
        "latest_required",
        "recent_preferred",
        "timeless_ok",
    ] = Field(
        description="How current the researched information needs to be."
    )

    output_format: Literal[
        "ranked_comparison",
        "market_mapping_table",
        "academic_summary",
        "travel_itinerary",
        "general_report",
    ] = Field(
        description="The most suitable final response/report format."
    )