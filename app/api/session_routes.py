"""Session management API endpoints."""

# TODO: Implement session endpoints
"""
Session API routes.

Future enhancement:
This module will manage persisted research sessions when we add:
- thread_id continuation
- Neon PostgreSQL
- saved chat history
- session listing and loading

MVP note:
No persistent session management is implemented yet.
"""

from typing import Any

from fastapi import APIRouter


router = APIRouter()


@router.get("/")
def list_sessions_placeholder() -> dict[str, Any]:
    """
    Placeholder endpoint for future session listing.
    """

    return {
        "status": "not_implemented",
        "message": (
            "Persistent session management is not implemented in the MVP. "
            "For now, session_id is only used as an in-memory LangGraph thread_id."
        ),
    }


@router.get("/{session_id}")
def get_session_placeholder(session_id: str) -> dict[str, Any]:
    """
    Placeholder endpoint for future session retrieval.
    """

    return {
        "status": "not_implemented",
        "session_id": session_id,
        "message": (
            "Loading saved sessions by session_id will be added in a future version."
        ),
    }

