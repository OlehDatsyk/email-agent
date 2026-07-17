"""
Tool base contract.

Every agent tool is a small, self-contained callable with a fixed
signature: it takes the user's instruction plus optional email context
and preferences, calls the OpenAI Responses API for the actual language
work, and returns a `(structured_result, human_summary)` pair. The
`human_summary` is what gets narrated back to the user; the structured
result is what the frontend can render richly (e.g. a draft with a
separate subject/body).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Protocol

from pydantic import BaseModel


@dataclass(slots=True)
class ToolContext:
    """Everything a tool needs to do its job."""

    instruction: str
    email_subject: str = ""
    email_body: str = ""
    tone: str = "professional"
    language: str = "English"
    target_language: str = "Spanish"
    preferences_text: str = ""


class ToolResult(BaseModel):
    """Normalized output every tool returns to the executor."""

    summary: str
    data: dict[str, Any]


class ToolFunction(Protocol):
    """Callable signature every tool module must implement as `run`."""

    def __call__(self, ctx: ToolContext) -> ToolResult: ...


@dataclass(slots=True)
class ToolSpec:
    """Registry entry describing a tool: its metadata and its `run` fn."""

    name: str
    description: str
    run: Callable[[ToolContext], ToolResult]
