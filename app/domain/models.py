"""
Domain entities.

Plain, framework-agnostic representations of the core concepts in the
Email Agent domain: emails, conversation turns, prompt templates and
user preferences. These are persistence- and transport-agnostic; the
`infrastructure` layer maps them to/from SQLite rows and the `api`
layer maps them to/from HTTP payloads.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from uuid import uuid4


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return uuid4().hex


class EmailCategory(StrEnum):
    """Categories the agent can assign to an email."""

    WORK = "work"
    PERSONAL = "personal"
    FINANCE = "finance"
    MARKETING = "marketing"
    SUPPORT = "support"
    URGENT = "urgent"
    SPAM = "spam"
    OTHER = "other"


class EmailStatus(StrEnum):
    """Lifecycle state of an email in the inbox."""

    UNREAD = "unread"
    READ = "read"
    REPLIED = "replied"
    ARCHIVED = "archived"


class MessageRole(StrEnum):
    """Role of a single turn inside the agent's conversation memory."""

    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"
    SYSTEM = "system"


@dataclass(slots=True)
class Email:
    """A single email in the local inbox."""

    id: str = field(default_factory=_new_id)
    sender: str = ""
    recipient: str = ""
    subject: str = ""
    body: str = ""
    category: EmailCategory = EmailCategory.OTHER
    status: EmailStatus = EmailStatus.UNREAD
    summary: str | None = None
    received_at: datetime = field(default_factory=_now)


@dataclass(slots=True)
class ConversationMessage:
    """A single turn of conversation memory tied to a session."""

    id: str = field(default_factory=_new_id)
    session_id: str = "default"
    role: MessageRole = MessageRole.USER
    content: str = ""
    tool_name: str | None = None
    created_at: datetime = field(default_factory=_now)


@dataclass(slots=True)
class PromptTemplate:
    """A reusable prompt template shown in the Dashboard's template tab."""

    id: str = field(default_factory=_new_id)
    name: str = ""
    description: str = ""
    tool: str = "draft_email"
    prompt: str = ""
    created_at: datetime = field(default_factory=_now)


@dataclass(slots=True)
class UserPreference:
    """A single key/value user preference (tone, signature, language, ...)."""

    key: str = ""
    value: str = ""
    updated_at: datetime = field(default_factory=_now)


@dataclass(slots=True)
class AgentStep:
    """One step of an agent's plan/execution trace, surfaced to the UI."""

    id: str = field(default_factory=_new_id)
    session_id: str = "default"
    step_type: str = "plan"  # plan | tool_call | tool_result | final
    label: str = ""
    detail: str = ""
    created_at: datetime = field(default_factory=_now)
