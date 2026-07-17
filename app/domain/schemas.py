"""
Pydantic v2 schemas (DTOs).

These are the shapes that cross the HTTP boundary: request bodies,
response payloads and the structured-output contracts the agent asks
the OpenAI Responses API to fill in. Keeping them separate from the
`domain.models` dataclasses lets the API evolve independently of the
internal domain representation.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models import EmailCategory, EmailStatus, MessageRole

# ---------------------------------------------------------------------------
# Emails
# ---------------------------------------------------------------------------


class EmailCreate(BaseModel):
    """Payload used to add an email to the local inbox."""

    sender: str = Field(min_length=1, max_length=320)
    recipient: str = Field(default="me@example.com", max_length=320)
    subject: str = Field(default="", max_length=500)
    body: str = Field(min_length=1)


class EmailRead(BaseModel):
    """Email as returned to the frontend."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    sender: str
    recipient: str
    subject: str
    body: str
    category: EmailCategory
    status: EmailStatus
    summary: str | None = None
    received_at: datetime


class EmailUpdate(BaseModel):
    """Partial update, e.g. marking an email as read or archived."""

    status: EmailStatus | None = None
    category: EmailCategory | None = None
    summary: str | None = None


# ---------------------------------------------------------------------------
# Structured tool outputs (what we ask the model to return)
# ---------------------------------------------------------------------------


class DraftResult(BaseModel):
    """Structured output for drafting/replying/tone/grammar tools."""

    subject: str = Field(description="Suggested subject line")
    body: str = Field(description="Full email body, ready to send")
    notes: str = Field(default="", description="Short note about the changes made")


class SummaryResult(BaseModel):
    """Structured output for the summarize tool."""

    summary: str = Field(description="Concise summary, 2-4 sentences")
    key_points: list[str] = Field(default_factory=list, description="Bullet key points")


class CategoryResult(BaseModel):
    """Structured output for the categorize tool."""

    category: EmailCategory
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str = Field(default="", description="One-sentence justification")


class ActionItemsResult(BaseModel):
    """Structured output for the extract-action-items tool."""

    action_items: list[str] = Field(default_factory=list)
    deadlines: list[str] = Field(default_factory=list, description="Any dates/deadlines mentioned")


class TranslationResult(BaseModel):
    """Structured output for the translate tool."""

    translated_subject: str
    translated_body: str
    source_language_detected: str


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

ToolName = Literal[
    "draft_email",
    "reply_email",
    "summarize_email",
    "categorize_email",
    "grammar_correction",
    "tone_improvement",
    "translate_email",
    "extract_action_items",
]


class AgentRunRequest(BaseModel):
    """A user request sent to the autonomous agent."""

    session_id: str = Field(default="default", max_length=100)
    instruction: str = Field(min_length=1, description="What the user wants the agent to do")
    email_id: str | None = Field(default=None, description="Optional email this task relates to")
    context: str | None = Field(default=None, description="Extra free-form context, e.g. pasted email text")
    preferred_tool: ToolName | None = Field(
        default=None, description="Force a specific tool instead of letting the planner choose"
    )


class AgentStepRead(BaseModel):
    """A single step in the agent's reasoning/execution trace."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    step_type: str
    label: str
    detail: str
    created_at: datetime


class AgentRunResponse(BaseModel):
    """Final, non-streamed result of an agent run."""

    session_id: str
    steps: list[AgentStepRead]
    final_answer: str
    structured_result: dict[str, Any] | None = None


# ---------------------------------------------------------------------------
# Memory / conversation
# ---------------------------------------------------------------------------


class ConversationMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    session_id: str
    role: MessageRole
    content: str
    tool_name: str | None = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Preferences
# ---------------------------------------------------------------------------


class PreferenceUpdate(BaseModel):
    key: str = Field(min_length=1, max_length=100)
    value: str = Field(max_length=2000)


class PreferenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    key: str
    value: str
    updated_at: datetime


# ---------------------------------------------------------------------------
# Prompt templates
# ---------------------------------------------------------------------------


class PromptTemplateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=1000)
    tool: ToolName = "draft_email"
    prompt: str = Field(min_length=1)


class PromptTemplateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str
    tool: str
    prompt: str
    created_at: datetime
