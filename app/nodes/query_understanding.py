"""Query understanding and parsing node."""

# TODO: Implement query understanding logic


"""
Query understanding node.

This node classifies the user query into one of the supported research use cases
and extracts constraints, freshness requirement, and preferred output format.
"""

from app.graph.state import ResearchState
from app.prompts.query_prompts import (
    QUERY_TYPE_GUIDE,
    QUERY_UNDERSTANDING_PROMPT,
)
from app.schemas.query_schema import QueryUnderstanding
from app.services.llm_service import get_structured_llm


def classify_query_and_extract_constraints(state: ResearchState) -> dict:
    """
    Classify the user query and extract structured requirements.

    Reads:
    - user_query

    Writes:
    - query_type
    - constraints
    - freshness_requirement
    - output_format
    """

    user_query = state["user_query"]

    prompt = QUERY_UNDERSTANDING_PROMPT.format(
        query_type_guide=QUERY_TYPE_GUIDE,
        user_query=user_query,
    )

    result = get_structured_llm(QueryUnderstanding).invoke(prompt)

    return {
        "query_type": result.query_type,
        "constraints": result.constraints,
        "freshness_requirement": result.freshness_requirement,
        "output_format": result.output_format,
    }