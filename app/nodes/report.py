"""Report generation node."""

# TODO: Implement report generation


"""
Report generation nodes.

This file contains:
- write_report
- verify_report
- final_output
"""

from langchain_core.messages import AIMessage

from app.graph.state import ResearchState
from app.prompts.report_prompts import (
    REPORT_CORRECTION_PROMPT,
    REPORT_VERIFICATION_PROMPT,
    REPORT_WRITER_PROMPT,
)
from app.schemas.report_schema import ReportVerification
from app.services.llm_service import get_llm, get_structured_llm


def write_report(state: ResearchState) -> dict:
    """
    Write the draft final report.

    Reads:
    - synthesis
    - evidence
    - output_format
    - query_type

    Writes:
    - draft_report
    """

    llm = get_llm()

    prompt = REPORT_WRITER_PROMPT.format(
        user_query=state["user_query"],
        query_type=state["query_type"],
        output_format=state["output_format"],
        synthesis=state.get("synthesis", {}),
        evidence=state.get("evidence", []),
    )

    response = llm.invoke(prompt)

    return {
        "draft_report": response.content
    }


def verify_report(state: ResearchState) -> dict:
    """
    Verify the draft report against the evidence.

    Reads:
    - draft_report
    - evidence
    - constraints

    Writes:
    - verification_result
    - final_report
    """

    # llm = get_llm()

    verification_prompt = REPORT_VERIFICATION_PROMPT.format(
        draft_report=state.get("draft_report", ""),
        constraints=state.get("constraints", {}),
        evidence=state.get("evidence", []),
    )

    # verification = llm.with_structured_output(ReportVerification).invoke(
    #     verification_prompt
    # )
    verification = get_structured_llm(ReportVerification).invoke(
        verification_prompt
    )

    if verification.has_critical_issues:
        fix_prompt = REPORT_CORRECTION_PROMPT.format(
            draft_report=state.get("draft_report", ""),
            verification_feedback=verification.model_dump(),
            evidence=state.get("evidence", []),
        )

        fixed_response = llm.invoke(fix_prompt)
        final_report = fixed_response.content
    else:
        final_report = state.get("draft_report", "")

    return {
        "verification_result": verification.model_dump(),
        "final_report": final_report,
    }


def final_output(state: ResearchState) -> dict:
    """
    Prepare final output for the user.

    Reads:
    - final_report

    Writes:
    - conversation_messages
    """

    final_report = state.get("final_report", "")

    return {
        "conversation_messages": [
            AIMessage(content=final_report)
        ]
    }