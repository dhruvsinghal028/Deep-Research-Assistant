"""Memory and context API endpoints."""

# TODO: Implement memory management endpoints

"""
Memory API routes.

Future enhancement:
This module will manage long-term semantic memory when we add:
- Neon PostgreSQL
- pgvector
- saved evidence
- saved reports
- cross-session retrieval

MVP note:
No long-term memory is implemented yet.
"""

from typing import Any

from fastapi import APIRouter


router = APIRouter()


@router.get("/")
def memory_placeholder() -> dict[str, Any]:
    """
    Placeholder endpoint for future memory status.
    """

    return {
        "status": "not_implemented",
        "message": (
            "Long-term memory is not implemented in the MVP. "
            "This endpoint is reserved for future Neon PostgreSQL and pgvector features."
        ),
    }


@router.get("/search")
def search_memory_placeholder(query: str | None = None) -> dict[str, Any]:
    """
    Placeholder endpoint for future semantic memory search.
    """

    return {
        "status": "not_implemented",
        "query": query,
        "message": (
            "Semantic memory search will be added in a future version."
        ),
    }
