"""Source collection and ranking node."""

# TODO: Implement source collection and ranking


"""
Source processing nodes.

This file contains nodes for:
- selecting best sources
- normalising source content
- scoring and deduplicating sources
"""

from app.graph.state import ResearchState
from app.prompts.source_prompts import (
    SOURCE_SCORING_PROMPT,
    SOURCE_SELECTION_PROMPT,
)
from app.schemas.source_schema import SourceSelectionList, ScoredSourceList
# from app.services.llm_service import get_llm
from app.services.llm_service import get_structured_llm
from app.utils.id_utils import generate_id
from app.utils.text_utils import truncate_text


def select_best_sources(state: ResearchState) -> dict:
    """
    Select useful sources from raw search results.

    Reads:
    - raw_search_results
    - user_query
    - constraints
    - research_route
    - search_budget

    Writes:
    - selected_sources
    """

    # llm = get_llm()

    max_sources = state.get("search_budget", {}).get("max_sources_to_extract", 6)

    prompt = SOURCE_SELECTION_PROMPT.format(
        user_query=state["user_query"],
        research_route=state["research_route"],
        constraints=state.get("constraints", {}),
        raw_search_results=state.get("raw_search_results", []),
    )

    # result = llm.with_structured_output(SourceSelectionList).invoke(prompt)
    result = get_structured_llm(SourceSelectionList).invoke(prompt)

    selected_sources = [source.model_dump() for source in result.sources]

    return {
        "selected_sources": selected_sources[:max_sources]
    }


def extract_source_content(state: ResearchState) -> dict:
    """
    Normalise selected source content into a standard internal format.

    Reads:
    - selected_sources

    Writes:
    - extracted_sources

    MVP note:
    Exa may already provide snippets, text, or highlights.
    This node does not perform heavy crawling yet.
    It simply normalises whatever content is available.
    """

    extracted_sources = []

    for source in state.get("selected_sources", []):
        source_id = source.get("source_id") or generate_id("S")

        content = (
            source.get("content")
            or source.get("text")
            or source.get("snippet")
            or ""
        )

        highlights = source.get("highlights", [])

        if highlights and isinstance(highlights, list):
            highlight_text = "\n".join(str(item) for item in highlights)
            content = f"{content}\n\nHighlights:\n{highlight_text}".strip()

        extracted_sources.append(
            {
                "source_id": source_id,
                "title": source.get("title", ""),
                "url": source.get("url", ""),
                "content": truncate_text(content, max_chars=8000),
                "snippet": source.get("snippet", ""),
                "published_date": source.get("published_date"),
                "reason_selected": source.get("reason_selected", ""),
            }
        )

    return {
        "extracted_sources": extracted_sources
    }


def score_and_deduplicate_sources(state: ResearchState) -> dict:
    """
    Score sources and remove duplicates.

    Reads:
    - extracted_sources
    - user_query
    - constraints

    Writes:
    - scored_sources
    """

    # llm = get_llm()

    prompt = SOURCE_SCORING_PROMPT.format(
        user_query=state["user_query"],
        constraints=state.get("constraints", {}),
        extracted_sources=state.get("extracted_sources", []),
    )

    # result = llm.with_structured_output(ScoredSourceList).invoke(prompt)
    result = get_structured_llm(ScoredSourceList).invoke(prompt)

    scored_sources = [
        source.model_dump()
        for source in result.sources
        if source.keep
    ]

    return {
        "scored_sources": scored_sources
    }