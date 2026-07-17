"""
Application configuration.

Centralises every environment-driven setting behind a single, typed
`Settings` object so the rest of the codebase never touches `os.environ`
directly. Values are loaded from a `.env` file (via python-dotenv, wired
through pydantic-settings) with sensible defaults for local development.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Typed application settings, populated from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- OpenAI -------------------------------------------------------
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4.1-mini", alias="OPENAI_MODEL")

    # --- Application ----------------------------------------------------
    app_env: str = Field(default="development", alias="APP_ENV")
    app_host: str = Field(default="127.0.0.1", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # --- Database ---------------------------------------------------------
    database_path: str = Field(default="data/email_agent.db", alias="DATABASE_PATH")

    # --- Agent defaults -----------------------------------------------
    default_tone: str = Field(default="professional", alias="DEFAULT_TONE")
    default_language: str = Field(default="English", alias="DEFAULT_LANGUAGE")
    max_agent_steps: int = Field(default=6, alias="MAX_AGENT_STEPS")

    @property
    def database_full_path(self) -> Path:
        """Absolute path to the SQLite database file."""
        path = Path(self.database_path)
        if not path.is_absolute():
            path = BASE_DIR / path
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def is_configured(self) -> bool:
        """Whether a real OpenAI API key has been supplied."""
        return bool(self.openai_api_key) and not self.openai_api_key.startswith("sk-your-api-key")


@lru_cache
def get_settings() -> Settings:
    """Return a cached, process-wide `Settings` instance."""
    return Settings()
