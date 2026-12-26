"""
Agent executor.

Orchestrates a full agent run: load memory -> plan -> resolve & execute
a tool -> narrate a final answer -> persist the trace and conversation
turns. Exposes both a synchronous `run()` (used by the plain JSON
endpoint) and a generator-based `run_streaming()` (used by the
Server-Sent-Events endpoint) so the dashboard can show live planning
and tool-call progress.
"""

from __future__ import annotations

import time
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

from openai import APIConnectionError, APIStatusError, AuthenticationError

from app.agent.memory import AgentMemory
from app.agent.planner import build_plan, resolve_tool
from app.agent.registry import TOOL_REGISTRY
from app.agent.tools.base import ToolContext
from app.core.config import get_settings
from app.core.logging import get_logger
from app.domain.models import AgentStep
from app.domain.schemas import AgentRunRequest, AgentRunResponse, AgentStepRead
from app.infrastructure.repositories import AgentStepRepository, EmailRepository
from app.services.openai_service import get_client

logger = get_logger(__name__)


@dataclass(slots=True)
class StreamEvent:
    """One event emitted while an agent run streams to the client."""

    event: str  # plan | tool_call | tool_result | final | error
    data: dict[str, Any]


class AgentExecutor:
    """Runs the plan -> tool -> narrate loop for a single agent request."""

    def __init__(self) -> None:
        self._memory = AgentMemory()
        self._steps = AgentStepRepository()
        self._emails = EmailRepository()

    # --- Shared setup ---------------------------------------------------

    def _load_email_context(self, email_id: str | None, fallback_context: str | None) -> tuple[str, str]:
        if email_id:
            email = self._emails.get(email_id)
            if email:
                return email.subject, email.body
        return "", fallback_context or ""

    def _record(self, session_id: str, step_type: str, label: str, detail: str) -> AgentStepRead:
        step = AgentStep(session_id=session_id, step_type=step_type, label=label, detail=detail)
        self._steps.add(step)
        return AgentStepRead.model_validate(step)

    # --- Synchronous run --------------------------------------------------

    def run(self, request: AgentRunRequest) -> AgentRunResponse:
        settings = get_settings()
        session_id = request.session_id
        recorded_steps: list[AgentStepRead] = []

        self._memory.remember_user_turn(session_id, request.instruction)

        working_memory = self._memory.load(session_id)
        plan = build_plan(instruction=request.instruction, context=working_memory.as_context_block())
        recorded_steps.append(
            self._record(session_id, "plan", f"Goal: {plan.goal}", "\n".join(s.step for s in plan.steps))
        )

        tool_name = resolve_tool(plan=plan, instruction=request.instruction, preferred_tool=request.preferred_tool)
        recorded_steps.append(self._record(session_id, "tool_call", f"Calling tool: {tool_name}", ""))

        subject, body = self._load_email_context(request.email_id, request.context)
        ctx = ToolContext(
            instruction=request.instruction,
            email_subject=subject,
            email_body=body,
            tone=self._memory.tone_preference(settings.default_tone),
            language=self._memory.language_preference(settings.default_language),
            preferences_text=working_memory.preferences,
        )

        tool_spec = TOOL_REGISTRY[tool_name]
        try:
            result = tool_spec.run(ctx)
        except Exception as exc:  # noqa: BLE001 - surfaced to the user as a failed step
            logger.exception("Tool '%s' failed", tool_name)
            recorded_steps.append(self._record(session_id, "tool_result", "Tool failed", str(exc)))
            final_answer = f"I ran into an error while running '{tool_name}': {exc}"
            self._memory.remember_assistant_turn(session_id, final_answer, tool_name=tool_name)
            return AgentRunResponse(
                session_id=session_id, steps=recorded_steps, final_answer=final_answer, structured_result=None
            )

        recorded_steps.append(self._record(session_id, "tool_result", result.summary, str(result.data)))
        recorded_steps.append(self._record(session_id, "final", "Done", result.summary))

        self._memory.remember_assistant_turn(session_id, result.summary, tool_name=tool_name)

        return AgentRunResponse(
            session_id=session_id,
            steps=recorded_steps,
            final_answer=result.summary,
            structured_result=result.data,
        )

    # --- Streaming run (SSE) ----------------------------------------------

    def run_streaming(self, request: AgentRunRequest) -> Iterator[StreamEvent]:
        settings = get_settings()
        session_id = request.session_id

        self._memory.remember_user_turn(session_id, request.instruction)
        working_memory = self._memory.load(session_id)

        yield StreamEvent("status", {"message": "Planning..."})
        plan = build_plan(instruction=request.instruction, context=working_memory.as_context_block())
        plan_detail = "\n".join(f"{i + 1}. {s.step}" for i, s in enumerate(plan.steps))
        self._record(session_id, "plan", f"Goal: {plan.goal}", plan_detail)
        yield StreamEvent("plan", {"goal": plan.goal, "steps": plan_detail})

        tool_name = resolve_tool(plan=plan, instruction=request.instruction, preferred_tool=request.preferred_tool)
        self._record(session_id, "tool_call", f"Calling tool: {tool_name}", "")
        yield StreamEvent("tool_call", {"tool": tool_name})

        subject, body = self._load_email_context(request.email_id, request.context)
        ctx = ToolContext(
            instruction=request.instruction,
            email_subject=subject,
            email_body=body,
            tone=self._memory.tone_preference(settings.default_tone),
            language=self._memory.language_preference(settings.default_language),
            preferences_text=working_memory.preferences,
        )

        tool_spec = TOOL_REGISTRY[tool_name]
        try:
            result = tool_spec.run(ctx)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Tool '%s' failed during streaming run", tool_name)
            self._record(session_id, "tool_result", "Tool failed", str(exc))
            yield StreamEvent("error", {"message": str(exc)})
            return

        self._record(session_id, "tool_result", result.summary, str(result.data))
        yield StreamEvent("tool_result", {"summary": result.summary, "data": result.data})

        self._record(session_id, "final", "Done", result.summary)
        self._memory.remember_assistant_turn(session_id, result.summary, tool_name=tool_name)
        yield StreamEvent("final", {"summary": result.summary, "data": result.data})


_CONNECTIVITY_TTL_SECONDS = 60.0
_connectivity_cache: tuple[float, bool] | None = None


def check_openai_connectivity() -> bool:
    """Whether OpenAI accepts the configured key; never raises.

    Fetches the configured model's metadata, which uses no tokens, so a
    wrong or revoked key and network trouble show up as unreachable. The
    dashboard polls this every 15 seconds, so the answer is cached for a
    minute.
    """
    global _connectivity_cache
    settings = get_settings()
    if not settings.is_configured:
        return False
    now = time.monotonic()
    if _connectivity_cache is not None and now - _connectivity_cache[0] < _CONNECTIVITY_TTL_SECONDS:
        return _connectivity_cache[1]
    try:
        get_client().with_options(timeout=5.0, max_retries=0).models.retrieve(settings.openai_model)
        reachable = True
    except (AuthenticationError, APIConnectionError):
        reachable = False
    except APIStatusError:
        # Any other HTTP answer (e.g. a key restricted from reading model
        # metadata) still means OpenAI is reachable and the key is valid.
        reachable = True
    except Exception:  # noqa: BLE001 - a status check must never fail the endpoint
        logger.exception("OpenAI connectivity check failed")
        reachable = False
    _connectivity_cache = (now, reachable)
    return reachable
