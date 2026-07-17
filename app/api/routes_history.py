"""History routes: conversation memory and past agent runs for a session."""

from __future__ import annotations

from fastapi import APIRouter

from app.domain.schemas import AgentStepRead, ConversationMessageRead
from app.infrastructure.repositories import AgentStepRepository, ConversationRepository

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("/{session_id}/conversation", response_model=list[ConversationMessageRead])
def get_conversation(session_id: str, limit: int = 50) -> list[ConversationMessageRead]:
    repo = ConversationRepository()
    messages = repo.list_for_session(session_id, limit=limit)
    return [ConversationMessageRead.model_validate(m, from_attributes=True) for m in messages]


@router.get("/{session_id}/steps", response_model=list[AgentStepRead])
def get_steps(session_id: str, limit: int = 200) -> list[AgentStepRead]:
    repo = AgentStepRepository()
    steps = repo.list_for_session(session_id, limit=limit)
    return [AgentStepRead.model_validate(s, from_attributes=True) for s in steps]
