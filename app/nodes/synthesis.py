"""Research synthesis node."""

# TODO: Implement research synthesis logic

"""
Synthesis node.

This node combines evidence and analysis into final reasoning.
"""

from app.graph.state import ResearchState
from app.prompts.report_prompts import SYNTHESIS_PROMPT
from app.schemas.report_schema import ResearchSynthesis
# from app.services.llm_service import get_llm
from app.services.llm_service import get_structured_llm


def synthesise_findings(state: ResearchState) -> dict:
    """
    Synthesize findings from evidence and analysis.

    Reads:
    - evidence
    - analysis
    - constraints
    - query_type
    - output_format

    Writes:
    - synthesis
    """

    # llm = get_llm()

    prompt = SYNTHESIS_PROMPT.format(
        user_query=state["user_query"],
        query_type=state["query_type"],
        output_format=state["output_format"],
        constraints=state.get("constraints", {}),
        evidence=state.get("evidence", []),
        analysis=state.get("analysis", {}),
    )

    # result = llm.with_structured_output(ResearchSynthesis).invoke(prompt)
    result = get_structured_llm(ResearchSynthesis).invoke(prompt)

    return {
        "synthesis": result.model_dump()
    }