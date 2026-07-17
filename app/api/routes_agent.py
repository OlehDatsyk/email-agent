"""Agent routes: run the agent synchronously or stream its progress."""

from __future__ import annotations

import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.agent.executor import AgentExecutor
from app.agent.registry import TOOL_REGISTRY
from app.core.logging import get_logger
from app.domain.schemas import AgentRunRequest, AgentRunResponse

router = APIRouter(prefix="/api/agent", tags=["agent"])
logger = get_logger(__name__)


@router.get("/tools")
def list_tools() -> list[dict[str, str]]:
    return [{"name": spec.name, "description": spec.description} for spec in TOOL_REGISTRY.values()]


@router.post("/run", response_model=AgentRunResponse)
def run_agent(request: AgentRunRequest) -> AgentRunResponse:
    executor = AgentExecutor()
    return executor.run(request)


def _sse_format(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/stream")
def stream_agent(request: AgentRunRequest) -> StreamingResponse:
    executor = AgentExecutor()

    def event_generator():
        try:
            for step in executor.run_streaming(request):
                yield _sse_format(step.event, step.data)
        except Exception as exc:  # noqa: BLE001 - surfaced to the client as an SSE error event
            logger.exception("Streaming agent run failed")
            yield _sse_format("error", {"message": str(exc)})

    return StreamingResponse(event_generator(), media_type="text/event-stream")
