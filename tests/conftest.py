"""Shared pytest fixtures.

Every test gets an isolated, temporary SQLite database so tests never
touch (or depend on) the real `data/email_agent.db` file, and can run
fully in parallel-safe isolation.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from app.core.config import get_settings
from app.infrastructure.database import init_db


@pytest.fixture(autouse=True)
def isolated_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_path = tmp_path / "test_email_agent.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key-not-real")
    get_settings.cache_clear()
    init_db()
    yield
    get_settings.cache_clear()
