"""
OpenAI Responses API client wrapper.

This is the only module in the codebase that talks to the OpenAI SDK
directly. It exposes three small, purpose-built primitives used by the
agent layer:

* `create_structured` - one-shot call that returns a validated Pydantic
  model, used by individual tools (summarize, categorize, draft, ...).
* `create_plan` - asks the model to produce a short multi-step plan
  (planning + multi-step reasoning) before any tool is executed.
* `stream_text` - streams a plain-text completion, used for the final
  narration the agent sends back to the UI over Server-Sent Events.

All calls go through the `openai.OpenAI` client's Responses API
(`client.responses.create`), which is the current recommended surface
for both plain and structured/streaming generation.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import TypeVar

from openai import OpenAI
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

TModel = TypeVar("TModel", bound=BaseModel)

_client: OpenAI | None = None


def get_client() -> OpenAI:
    """Return a process-wide `OpenAI` client, created lazily."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


class PlanStep(BaseModel):
    """A single step of the agent's plan."""

    step: str
    tool: str | None = None
    reason: str = ""


class AgentPlan(BaseModel):
    """The full plan returned by the planning call."""

    goal: str
    steps: list[PlanStep]


def create_plan(*, instruction: str, context: str, available_tools: list[str]) -> AgentPlan:
    """Ask the model to break the user's instruction into a short plan.

    This is the "planning" and "multi-step reasoning" capability of the
    agent: before any tool runs, the model states the goal and a small
    ordered list of steps (each optionally tied to a concrete tool).
    """
    settings = get_settings()
    client = get_client()

    system = (
        "You are the planning module of an autonomous email assistant. "
        "Given a user's instruction, produce a short, concrete plan of at most "
        f"{settings.max_agent_steps} steps. Each step may reference at most one tool "
        f"from this list: {', '.join(available_tools)}. If no tool is needed for a step, "
        "leave the tool field empty. Keep every step to a single short sentence."
    )
    user_content = f"Instruction: {instruction}\n\nContext:\n{context or '(none provided)'}"

    logger.info("Requesting agent plan for instruction: %s", instruction[:120])
    response = client.responses.parse(
        model=settings.openai_model,
        input=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_content},
        ],
        text_format=AgentPlan,
    )
    plan = response.output_parsed
    logger.info("Plan received with %d step(s)", len(plan.steps))
    return plan


def create_structured(
    *,
    system_prompt: str,
    user_prompt: str,
    schema: type[TModel],
) -> TModel:
    """One-shot call that returns output validated against `schema`.

    Uses the Responses API's structured output support
    (`client.responses.parse`) so the result is guaranteed to match the
    given Pydantic model, with no manual JSON parsing required.
    """
    settings = get_settings()
    client = get_client()

    logger.info("Structured call -> schema=%s", schema.__name__)
    response = client.responses.parse(
        model=settings.openai_model,
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        text_format=schema,
    )
    return response.output_parsed


def stream_text(*, system_prompt: str, user_prompt: str) -> Iterator[str]:
    """Stream a plain-text response chunk by chunk.

    Wraps `client.responses.stream`, yielding incremental text deltas as
    they arrive so the FastAPI layer can forward them to the browser
    over Server-Sent Events in near real time.
    """
    settings = get_settings()
    client = get_client()

    with client.responses.stream(
        model=settings.openai_model,
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    ) as stream:
        for event in stream:
            if event.type == "response.output_text.delta":
                yield event.delta
        stream.until_done()


def to_json_preview(model: BaseModel) -> str:
    """Compact JSON preview of a structured result, used in the trace/UI."""
    return json.dumps(model.model_dump(mode="json"), ensure_ascii=False)
