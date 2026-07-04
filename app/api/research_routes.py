"""
Research API routes.

This file exposes one active endpoint:

POST /research

The endpoint supports two modes:

1. Start mode:
    Provide user_query.
    Optional session_id can be provided. If omitted, the API generates one.

2. Resume mode:
    Provide session_id and decision.
    decision is passed back into LangGraph using Command(resume=...).

Examples:

Start research:
{
    "user_query": "Find best ASICS running shoes under ₹5000 in India",
    "session_id": "test101"
}

Resume with edited plan:
{
    "session_id": "test101",
    "decision": {
        "action": "EDIT_PLAN",
        "feedback": "Also include Amazon and Flipkart reviews."
    }
}

Resume and start actual research:
{
    "session_id": "test101",
    "decision": {
        "action": "START_RESEARCH"
    }
}
"""

from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from langchain_core.messages import BaseMessage
from langgraph.types import Command
from pydantic import BaseModel, Field, model_validator

from app.graph.graph_builder import build_research_graph


router = APIRouter()

# Keep one graph instance alive at application level.
# With the PostgreSQL-backed checkpointer, checkpoints are persisted by thread_id.
graph = build_research_graph()


class ResearchRequest(BaseModel):
    """
    Request body for the unified research endpoint.

    Start mode:
        Provide user_query.

    Resume mode:
        Provide session_id and decision.

    Rules:
        - Provide either user_query or decision.
        - Do not provide both user_query and decision.
        - session_id is required when decision is provided.
        - session_id is optional when user_query is provided.
    """

    user_query: str | None = Field(
        default=None,
        description="The user's research query. Provide this to start research.",
    )

    session_id: str | None = Field(
        default=None,
        description=(
            "Session/thread ID. Optional for starting research. "
            "Required for resuming research."
        ),
    )

    decision: dict[str, Any] | None = Field(
        default=None,
        description=(
            "Human review decision used to resume a paused workflow. "
            "Example: {'action': 'START_RESEARCH'} or "
            "{'action': 'EDIT_PLAN', 'feedback': '...'}"
        ),
    )

    @model_validator(mode="after")
    def validate_start_or_resume(self) -> "ResearchRequest":
        """
        Validate that the request is either start mode or resume mode.
        """

        has_user_query = bool(self.user_query and self.user_query.strip())
        has_decision = self.decision is not None

        if has_user_query and has_decision:
            raise ValueError(
                "Provide either user_query to start research or decision to resume research, not both."
            )

        if not has_user_query and not has_decision:
            raise ValueError(
                "Provide user_query to start research or decision to resume research."
            )

        if has_decision and not self.session_id:
            raise ValueError(
                "session_id is required when resuming research with decision."
            )

        return self


def _generate_session_id() -> str:
    """
    Generate a lightweight runtime session ID.
    """

    return f"session_{uuid4().hex[:12]}"


def _serialise_value(value: Any) -> Any:
    """
    Convert objects returned by LangGraph/LangChain into JSON-safe values.

    Handles:
    - BaseMessage
    - Pydantic models
    - LangGraph Interrupt objects
    - dict/list/tuple recursively
    """

    if isinstance(value, BaseMessage):
        return _serialise_value(value.model_dump())

    if hasattr(value, "model_dump"):
        try:
            return _serialise_value(value.model_dump())
        except Exception:
            pass

    # LangGraph Interrupt objects expose .value.
    if hasattr(value, "value"):
        try:
            return _serialise_value(value.value)
        except Exception:
            pass

    if isinstance(value, dict):
        return {
            str(key): _serialise_value(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [_serialise_value(item) for item in value]

    if isinstance(value, tuple):
        return [_serialise_value(item) for item in value]

    if isinstance(value, (str, int, float, bool)) or value is None:
        return value

    return str(value)


def _extract_interrupt_payloads(result: dict[str, Any]) -> list:
    """
    Extract interrupt payloads from a LangGraph result.

    LangGraph usually returns interrupts under the '__interrupt__' key.
    """

    interrupts = result.get("__interrupt__")

    if not interrupts:
        return []

    if isinstance(interrupts, (list, tuple)):
        return [_serialise_value(interrupt) for interrupt in interrupts]

    return [_serialise_value(interrupts)]


def _build_api_response(
    session_id: str,
    graph_result: dict[str, Any],
) -> dict[str, Any]:
    """
    Build a consistent API response for graph output.
    """

    interrupt_payloads = _extract_interrupt_payloads(graph_result)

    if interrupt_payloads:
        state_without_interrupts = {
            key: value
            for key, value in graph_result.items()
            if key != "__interrupt__"
        }

        return {
            "session_id": session_id,
            "status": "interrupted",
            "interrupts": interrupt_payloads,
            "state": _serialise_value(state_without_interrupts),
            "final_report": None,
        }

    final_report = graph_result.get("final_report")
    status = "completed" if final_report else "running"

    return {
        "session_id": session_id,
        "status": status,
        "interrupts": [],
        "state": _serialise_value(graph_result),
        "final_report": final_report,
    }


def _start_research(request: ResearchRequest) -> dict[str, Any]:
    """
    Start a new research workflow.
    """

    session_id = request.session_id or _generate_session_id()

    initial_state = {
        "user_query": request.user_query,
        "followup_round": 0,
        "errors": [],
        "cost_trace": [],
    }

    config = {
        "configurable": {
            "thread_id": session_id,
        }
    }

    result = graph.invoke(
        initial_state,
        config=config,
    )

    return _build_api_response(
        session_id=session_id,
        graph_result=result,
    )


def _resume_research(request: ResearchRequest) -> dict[str, Any]:
    """
    Resume a paused research workflow using a human decision.
    """

    config = {
        "configurable": {
            "thread_id": request.session_id,
        }
    }

    result = graph.invoke(
        Command(resume=request.decision),
        config=config,
    )

    return _build_api_response(
        session_id=request.session_id,
        graph_result=result,
    )


@router.post("")
def research(request: ResearchRequest) -> dict[str, Any]:
    """
    Unified research endpoint.

    Start research:
    {
        "user_query": "Find best ASICS running shoes under ₹5000 in India",
        "session_id": "test101"
    }

    Resume research:
    {
        "session_id": "test101",
        "decision": {
            "action": "START_RESEARCH"
        }
    }

    Edit plan:
    {
        "session_id": "test101",
        "decision": {
            "action": "EDIT_PLAN",
            "feedback": "Also include Amazon and Flipkart reviews."
        }
    }
    """

    try:
        if request.user_query:
            return _start_research(request)

        return _resume_research(request)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Failed to run research workflow.",
                "error": str(exc),
            },
        ) from exc