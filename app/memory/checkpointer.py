"""
PostgreSQL checkpointer for LangGraph.

This module creates a durable LangGraph checkpointer backed by Neon/PostgreSQL.

Checkpointing is used for:
- human-in-the-loop interrupt/resume
- thread-scoped graph state persistence
- resuming the same session_id/thread_id after server restart

This project intentionally uses PostgreSQL only.
There is no in-memory fallback.
"""

from typing import Any

import psycopg
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg.rows import dict_row

from app.config import settings


_checkpointer: Any | None = None
_postgres_connection: Any | None = None


def get_checkpointer() -> PostgresSaver:
    """
    Return a singleton PostgreSQL-backed LangGraph checkpointer.

    Raises:
        ValueError:
            If DATABASE_URL is missing.
    """

    global _checkpointer
    global _postgres_connection

    if _checkpointer is not None:
        return _checkpointer

    if not settings.database_url:
        raise ValueError(
            "DATABASE_URL is required for PostgreSQL checkpointing."
        )

    _postgres_connection = psycopg.connect(
        settings.database_url,
        autocommit=True,
        row_factory=dict_row,
    )

    _checkpointer = PostgresSaver(_postgres_connection)

    if settings.checkpoint_setup_on_start:
        _checkpointer.setup()

    return _checkpointer


def close_checkpointer() -> None:
    """
    Close the active PostgreSQL connection if one exists.

    This can be called during application shutdown.
    """

    global _checkpointer
    global _postgres_connection

    if _postgres_connection is not None:
        _postgres_connection.close()

    _postgres_connection = None
    _checkpointer = None