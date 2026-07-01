import psycopg
import pytest

from app.memory import checkpointer as checkpointer_module


def test_get_checkpointer_falls_back_to_in_memory_when_postgres_is_unavailable(monkeypatch):
    checkpointer_module._checkpointer = None
    checkpointer_module._postgres_connection = None

    def raise_connect(*args, **kwargs):
        raise psycopg.OperationalError("database unavailable")

    monkeypatch.setattr(checkpointer_module.psycopg, "connect", raise_connect)
    monkeypatch.setattr(checkpointer_module.settings, "database_url", "postgresql://example")

    checkpointer = checkpointer_module.get_checkpointer()

    assert checkpointer is not None
    assert checkpointer_module._checkpointer is checkpointer
    assert checkpointer_module._postgres_connection is None
