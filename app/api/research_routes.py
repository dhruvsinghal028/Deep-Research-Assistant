"""Research API endpoints."""

# TODO: Implement research query endpoints


"""
Research API routes.

This file exposes the active MVP endpoints:

POST /research/start
POST /research/resume

/start:
    Starts a new research workflow and should normally return a plan review
    interrupt.

/resume:
    Resumes a paused workflow after human decision:
    - EDIT_PLAN
    - START_RESEARCH

MVP note:
We use InMemorySaver in the graph, so the graph instance must remain alive
between /start and /resume calls. Therefore, the graph is created once at
module import time.

Important limitation:
Because the MVP uses in-memory checkpointing, session state is lost when the
FastAPI server restarts. Persistent session continuation will be added later
with PostgresSaver / Neon PostgreSQL.
"""

from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from langchain_core.messages import BaseMessage
from langgraph.types import Command
from pydantic import BaseModel, Field

from app.graph.graph_builder import build_research_graph

router = APIRouter()

# Important:
# Keep a single graph instance alive so InMemorySaver can retain checkpoints
# for interrupt/resume during the app process lifetime.
graph = build_research_graph()


class StartResearchRequest(BaseModel):
    """
    Request body for starting a new research workflow.
    """

    user_query: str = Field(
        description="The user's research query."
    )

    session_id: str | None = Field(
        default=None,
        description=(
            "Optional runtime session ID. If omitted, the API generates one. "
            "For MVP this maps to LangGraph thread_id."
        ),
    )


class ResumeResearchRequest(BaseModel):
    """
    Request body for resuming a paused research workflow.
    """

    session_id: str = Field(
        description="The same session_id returned by /research/start."
    )

    decision: dict[str, Any] = Field(
        description=(
            "Human review decision. Example: "
            "{'action': 'START_RESEARCH'} or "
            "{'action': 'EDIT_PLAN', 'feedback': '...'}"
        ),
    )


def _generate_session_id() -> str:
    """
    Generate a lightweight runtime session ID for MVP.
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
        return value.model_dump()

    if hasattr(value, "model_dump"):
        try:
            return value.model_dump()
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
    """Extract interrupt payloads from a LangGraph result.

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


@router.post("/start")
def start_research(request: StartResearchRequest) -> dict[str, Any]:
    """
    Start a new research workflow.

    Expected result:
    The graph should usually pause at the human plan review interrupt and
    return the generated plan.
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

    try:
        result = graph.invoke(
            initial_state,
            config=config,
        )

        return _build_api_response(
            session_id=session_id,
            graph_result=result,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Failed to start research workflow.",
                "error": str(exc),
            },
        ) from exc


@router.post("/resume")
def resume_research(request: ResumeResearchRequest) -> dict[str, Any]:
    """
    Resume a paused research workflow.

    Example decision payloads:

    Start research:
    {
        "action": "START_RESEARCH"
    }

    Edit plan:
    {
        "action": "EDIT_PLAN",
        "feedback": "Also include Amazon and Flipkart reviews."
    }
    """

    config = {
        "configurable": {
            "thread_id": request.session_id,
        }
    }

    try:
        result = graph.invoke(
            Command(resume=request.decision),
            config=config,
        )

        return _build_api_response(
            session_id=request.session_id,
            graph_result=result,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Failed to resume research workflow.",
                "error": str(exc),
            },
        ) from exc