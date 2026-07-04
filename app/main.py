# """
# FastAPI application entry point.

# Run locally:
# uv run uvicorn app.main:app --reload
# """

# from fastapi import FastAPI

# from app.api.memory_routes import router as memory_router
# from app.api.research_routes import router as research_router
# from app.api.session_routes import router as session_router


# app = FastAPI(
#     title="Deep Research Assistant",
#     description=(
#         "MVP deep research assistant using FastAPI, LangGraph, "
#         "Azure OpenAI, and Exa web search."
#     ),
#     version="0.1.0",
# )


# @app.get("/")
# def root() -> dict:
#     """
#     Basic health endpoint.
#     """

#     return {
#         "app": "Deep Research Assistant",
#         "status": "running",
#         "version": "0.1.0",
#     }


# @app.get("/health")
# def health_check() -> dict:
#     """
#     Health check endpoint.
#     """

#     return {
#         "status": "ok",
#     }


# app.include_router(
#     research_router,
#     prefix="/research",
#     tags=["Research"],
# )

# app.include_router(
#     session_router,
#     prefix="/sessions",
#     tags=["Sessions"],
# )

# app.include_router(
#     memory_router,
#     prefix="/memory",
#     tags=["Memory"],
# )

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


app.include_router(
    research_router,
    prefix="/research",
    tags=["Research"],
)