"""
Memory service.

Provides the agent's three kinds of memory described in the product
brief:

* Conversation memory - recent turns of a chat-like session.
* Recent emails - the last few inbox items, used as ambient context.
* User preferences - durable key/value settings (tone, language, ...).

This module is the only place that turns raw repository rows into the
compact context strings the agent/planner actually consumes.
"""

from __future__ import annotations

from app.core.logging import get_logger
from app.domain.models import ConversationMessage, MessageRole, UserPreference
from app.infrastructure.repositories import (
    ConversationRepository,
    EmailRepository,
    PreferenceRepository,
)

logger = get_logger(__name__)


class MemoryService:
    """Facade over conversation, recent-email and preference memory."""

    def __init__(self) -> None:
        self._conversations = ConversationRepository()
        self._emails = EmailRepository()
        self._preferences = PreferenceRepository()

    # --- Conversation memory ------------------------------------------

    def remember_turn(self, *, session_id: str, role: MessageRole, content: str, tool_name: str | None = None) -> None:
        message = ConversationMessage(session_id=session_id, role=role, content=content, tool_name=tool_name)
        self._conversations.add(message)

    def recall_conversation(self, session_id: str, limit: int = 10) -> str:
        messages = self._conversations.list_for_session(session_id, limit=limit)
        if not messages:
            return "(no prior conversation)"
        lines = [f"[{m.role.value}] {m.content}" for m in messages]
        return "\n".join(lines)

    def conversation_history(self, session_id: str, limit: int = 30) -> list[ConversationMessage]:
        return self._conversations.list_for_session(session_id, limit=limit)

    # --- Recent emails ---------------------------------------------------

    def recall_recent_emails(self, limit: int = 5) -> str:
        emails = self._emails.list_recent(limit=limit)
        if not emails:
            return "(no emails in inbox yet)"
        lines = [
            f"- From {e.sender} | Subject: {e.subject or '(no subject)'} | Category: {e.category.value}"
            for e in emails
        ]
        return "\n".join(lines)

    # --- Preferences ----------------------------------------------------

    def set_preference(self, key: str, value: str) -> UserPreference:
        preference = UserPreference(key=key, value=value)
        return self._preferences.set(preference)

    def get_preference(self, key: str, default: str = "") -> str:
        preference = self._preferences.get(key)
        return preference.value if preference else default

    def all_preferences(self) -> dict[str, str]:
        return {p.key: p.value for p in self._preferences.list_all()}

    def recall_preferences(self) -> str:
        prefs = self.all_preferences()
        if not prefs:
            return "(no saved preferences)"
        return "\n".join(f"- {k}: {v}" for k, v in prefs.items())
