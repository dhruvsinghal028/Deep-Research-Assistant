"""
Source collection and ranking nodes.

This file contains nodes for:
- selecting best sources
- normalising source content
- scoring and deduplicating sources
"""

from typing import Any

from app.graph.state import ResearchState
from app.prompts.source_prompts import (
    SOURCE_SCORING_PROMPT,
    SOURCE_SELECTION_PROMPT,
)
from app.schemas.source_schema import SourceSelectionList, ScoredSourceList
from app.services.llm_service import get_structured_llm
from app.utils.id_utils import generate_id
from app.utils.text_utils import truncate_text


def _normalise_url(url: str | None) -> str:
    """
    Normalise URL for deduplication.

    Args:
        url:
            Source URL.

    Returns:
        Lowercase stripped URL string.
    """

    if not url:
        return ""

    return url.strip().lower()


def _select_sources_with_task_coverage(
    selected_sources: list[dict[str, Any]],
    max_sources: int,
) -> list[dict[str, Any]]:
    """
    Select sources using coverage-first logic.

    Strategy:
    1. Deduplicate sources by URL.
    2. Pick one strong source per task_id first.
    3. Fill remaining slots with the strongest remaining sources.
    4. Never exceed max_sources.

    This avoids blindly slicing the first N sources and accidentally dropping
    sources for later task groups.
    """

    if max_sources <= 0:
        return []

    # =========================================================
    # Phase 1: Deduplicate by URL while preserving LLM order.
    # Assumption:
    # The LLM returns sources in roughly useful order.
    # =========================================================
    seen_urls: set[str] = set()
    deduped_sources: list[dict[str, Any]] = []

    for source in selected_sources:
        url = _normalise_url(source.get("url"))

        if not url:
            continue

        if url in seen_urls:
            continue

        seen_urls.add(url)
        deduped_sources.append(source)

    # =========================================================
    # Phase 2: Coverage pass.
    # Pick one source per primary task_id where possible.
    # =========================================================
    final_sources: list[dict[str, Any]] = []
    selected_urls: set[str] = set()
    covered_task_ids: set[str] = set()

    for source in deduped_sources:
        if len(final_sources) >= max_sources:
            break

        task_id = source.get("task_id")

        if not task_id:
            continue

        if task_id in covered_task_ids:
            continue

        url = _normalise_url(source.get("url"))

        final_sources.append(source)
        selected_urls.add(url)
        covered_task_ids.add(task_id)

    # =========================================================
    # Phase 3: Quality fill.
    # Use remaining slots for best remaining non-duplicate sources.
    # =========================================================
    for source in deduped_sources:
        if len(final_sources) >= max_sources:
            break

        url = _normalise_url(source.get("url"))

        if not url:
            continue

        if url in selected_urls:
            continue

        final_sources.append(source)
        selected_urls.add(url)

    return final_sources


def select_best_sources(state: ResearchState) -> dict:
    """
    Select the best evidence-ready sources from raw search results.

    Reads:
    - raw_search_results
    - user_query
    - constraints
    - research_route
    - search_budget

    Writes:
    - selected_sources
    """

    max_sources = state.get("search_budget", {}).get(
        "max_sources_to_extract",
        6,
    )

    prompt = SOURCE_SELECTION_PROMPT.format(
        user_query=state["user_query"],
        research_route=state["research_route"],
        constraints=state.get("constraints", {}),
        raw_search_results=state.get("raw_search_results", []),
        max_sources=max_sources,
    )

    result = get_structured_llm(SourceSelectionList).invoke(prompt)

    selected_sources = [
        source.model_dump()
        for source in result.sources
    ]

    coverage_selected_sources = _select_sources_with_task_coverage(
        selected_sources=selected_sources,
        max_sources=max_sources,
    )

    return {
        "selected_sources": coverage_selected_sources
    }


def extract_source_content(state: ResearchState) -> dict:
    """
    Normalise selected source content into a standard internal format.

    Reads:
    - selected_sources

    Writes:
    - extracted_sources

    Note:
    Exa may already provide snippets, text/content, or highlights.
    This node does not perform additional crawling.
    It normalises whatever content is already available.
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
                "task_id": source.get("task_id"),
                "supported_task_ids": source.get("supported_task_ids", []),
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

    prompt = SOURCE_SCORING_PROMPT.format(
        user_query=state["user_query"],
        constraints=state.get("constraints", {}),
        extracted_sources=state.get("extracted_sources", []),
    )

    result = get_structured_llm(ScoredSourceList).invoke(prompt)

    scored_sources = [
        source.model_dump()
        for source in result.sources
        if source.keep
    ]

    return {
        "scored_sources": scored_sources
    }