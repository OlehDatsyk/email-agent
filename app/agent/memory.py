"""
Agent working memory.

Assembles the three memory sources (conversation history, recent
emails, user preferences) into a single compact context blob the
planner and tools can use. This module is intentionally thin: all
persistence lives in `services.memory_service`; this just shapes that
data for consumption by the agent's reasoning steps.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.services.memory_service import MemoryService


@dataclass(slots=True)
class WorkingMemory:
    """A snapshot of everything the agent currently "remembers"."""

    conversation: str
    recent_emails: str
    preferences: str

    def as_context_block(self) -> str:
        return (
            f"Recent conversation:\n{self.conversation}\n\n"
            f"Recent emails in inbox:\n{self.recent_emails}\n\n"
            f"User preferences:\n{self.preferences}"
        )


class AgentMemory:
    """Loads and updates the agent's working memory for a session."""

    def __init__(self, memory_service: MemoryService | None = None) -> None:
        self._memory = memory_service or MemoryService()

    def load(self, session_id: str) -> WorkingMemory:
        return WorkingMemory(
            conversation=self._memory.recall_conversation(session_id),
            recent_emails=self._memory.recall_recent_emails(),
            preferences=self._memory.recall_preferences(),
        )

    def remember_user_turn(self, session_id: str, content: str) -> None:
        from app.domain.models import MessageRole

        self._memory.remember_turn(session_id=session_id, role=MessageRole.USER, content=content)

    def remember_assistant_turn(self, session_id: str, content: str, tool_name: str | None = None) -> None:
        from app.domain.models import MessageRole

        self._memory.remember_turn(
            session_id=session_id, role=MessageRole.ASSISTANT, content=content, tool_name=tool_name
        )

    def tone_preference(self, default: str) -> str:
        return self._memory.get_preference("tone", default)

    def language_preference(self, default: str) -> str:
        return self._memory.get_preference("language", default)
