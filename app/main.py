"""
FastAPI application entry point.

Run locally:
uv run uvicorn app.main:app --reload
"""

from fastapi import FastAPI

from app.api.research_routes import router as research_router

app = FastAPI(
    title="Deep Research Assistant",
    description=(
        "MVP deep research assistant using FastAPI, LangGraph, "
        "Azure OpenAI, and Exa web search."
    ),
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict:
    """
    Health check endpoint.
    """
    return {
        "app": "Deep Research Assistant",
        "status": "ok",
    }


app.include_router(
    research_router,
    prefix="/research",
    tags=["Research"],
)
