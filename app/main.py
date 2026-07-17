"""
FastAPI application entrypoint.

Wires together configuration, logging, the SQLite schema, all API
routers, and the static dashboard. Run directly with:

    uvicorn app.main:app --reload
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import (
    routes_agent,
    routes_history,
    routes_inbox,
    routes_settings,
    routes_templates,
)
from app.core.config import BASE_DIR, get_settings
from app.core.logging import configure_logging, get_logger
from app.infrastructure.database import init_db
from app.services.email_service import EmailService
from app.services.template_service import TemplateService

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting Email Agent (env=%s, model=%s)", settings.app_env, settings.openai_model)
    init_db()
    EmailService().seed_demo_inbox_if_empty()
    TemplateService().seed_defaults_if_empty()
    if not settings.is_configured:
        logger.warning(
            "OPENAI_API_KEY is not configured. Set it in your .env file before using agent features."
        )
    yield
    logger.info("Shutting down Email Agent")


app = FastAPI(
    title="Email Agent",
    description="An autonomous email AI agent with planning, tool calling, memory, and streaming.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(routes_inbox.router)
app.include_router(routes_agent.router)
app.include_router(routes_history.router)
app.include_router(routes_templates.router)
app.include_router(routes_settings.router)

STATIC_DIR = BASE_DIR / "app" / "static"
TEMPLATES_DIR = BASE_DIR / "app" / "templates"

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
def dashboard() -> FileResponse:
    return FileResponse(str(TEMPLATES_DIR / "index.html"))


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}
