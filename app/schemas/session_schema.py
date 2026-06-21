"""Session and continuation schemas."""

# TODO: Define session and continuation schemas


"""
Pydantic schemas for session management.

Future enhancement:
This file will be used when we implement session continuation,
thread_id-based chat loading, and persistent session history.

For MVP:
No active session persistence is implemented yet.
"""

from pydantic import BaseModel, Field


class SessionPlaceholder(BaseModel):
    """
    Placeholder schema for future session management.
    """

    message: str = Field(
        default="Session management will be implemented in a future version."
    )