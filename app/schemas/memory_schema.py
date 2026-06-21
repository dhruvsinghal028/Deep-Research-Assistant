"""Memory and context schemas."""

# TODO: Define memory and context schemas

"""
Pydantic schemas for long-term memory.

Future enhancement:
This file will be used when we implement:
- Neon PostgreSQL
- pgvector semantic memory
- saved research evidence
- saved reports
- cross-session memory retrieval

For MVP:
No long-term memory is implemented yet.
"""

from pydantic import BaseModel, Field


class MemoryPlaceholder(BaseModel):
    """
    Placeholder schema for future memory management.
    """

    message: str = Field(
        default="Long-term memory will be implemented in a future version."
    )
