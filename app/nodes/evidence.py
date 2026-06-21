"""Evidence extraction and synthesis node."""

# TODO: Implement evidence extraction logic

"""
Evidence analysis nodes.

This file contains:
- analyse_evidence
- gap_check
"""

from app.graph.state import ResearchState
from app.prompts.evidence_prompts import (
    EVIDENCE_ANALYSIS_PROMPT,
    GAP_CHECK_PROMPT,
)
from app.schemas.evidence_schema import GapCheck, ResearchAnalysis
# from app.services.llm_service import get_llm
from app.services.llm_service import get_structured_llm


def analyse_evidence(state: ResearchState) -> dict:
    """
    Extract structured evidence and analysis from scored sources.

    Reads:
    - scored_sources
    - query_type
    - constraints

    Writes:
    - evidence
    - analysis
    """

    # llm = get_llm()

    prompt = EVIDENCE_ANALYSIS_PROMPT.format(
        user_query=state["user_query"],
        query_type=state["query_type"],
        research_route=state["research_route"],
        constraints=state.get("constraints", {}),
        scored_sources=state.get("scored_sources", []),
    )

    # result = llm.with_structured_output(ResearchAnalysis).invoke(prompt)
    result = get_structured_llm(ResearchAnalysis).invoke(prompt)

    return {
        "evidence": [item.model_dump() for item in result.evidence],
        "analysis": result.model_dump(),
    }


def gap_check(state: ResearchState) -> dict:
    """
    Decide whether enough evidence exists.

    Reads:
    - evidence
    - analysis
    - constraints
    - search_budget
    - followup_round

    Writes:
    - gap_check
    """

    # llm = get_llm()

    prompt = GAP_CHECK_PROMPT.format(
        user_query=state["user_query"],
        constraints=state.get("constraints", {}),
        evidence=state.get("evidence", []),
        analysis=state.get("analysis", {}),
        followup_round=state.get("followup_round", 0),
        search_budget=state.get("search_budget", {}),
    )

    # result = llm.with_structured_output(GapCheck).invoke(prompt)
    result = get_structured_llm(GapCheck).invoke(prompt)

    return {
        "gap_check": result.model_dump()
    }