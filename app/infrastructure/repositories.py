"""
SQLite repositories.

Each repository owns all persistence logic for a single domain entity,
translating between `domain.models` dataclasses and SQLite rows. This
keeps SQL out of the service/agent layers entirely, so those layers can
be tested or swapped without touching storage concerns.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

from app.domain.models import (
    AgentStep,
    ConversationMessage,
    Email,
    EmailCategory,
    EmailStatus,
    MessageRole,
    PromptTemplate,
    UserPreference,
)
from app.infrastructure.database import get_connection


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


def _parse_dt(value: str) -> datetime:
    return datetime.fromisoformat(value)


class EmailRepository:
    """CRUD operations for `emails`."""

    def add(self, email: Email) -> Email:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO emails (id, sender, recipient, subject, body, category, status, summary, received_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    email.id,
                    email.sender,
                    email.recipient,
                    email.subject,
                    email.body,
                    email.category.value,
                    email.status.value,
                    email.summary,
                    _iso(email.received_at),
                ),
            )
        return email

    def get(self, email_id: str) -> Email | None:
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
        return self._row_to_email(row) if row else None

    def list_recent(self, limit: int = 50) -> list[Email]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM emails ORDER BY received_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [self._row_to_email(r) for r in rows]

    def update(
        self,
        email_id: str,
        *,
        status: EmailStatus | None = None,
        category: EmailCategory | None = None,
        summary: str | None = None,
    ) -> Email | None:
        existing = self.get(email_id)
        if existing is None:
            return None
        new_status = status or existing.status
        new_category = category or existing.category
        new_summary = summary if summary is not None else existing.summary
        with get_connection() as conn:
            conn.execute(
                "UPDATE emails SET status = ?, category = ?, summary = ? WHERE id = ?",
                (new_status.value, new_category.value, new_summary, email_id),
            )
        existing.status = new_status
        existing.category = new_category
        existing.summary = new_summary
        return existing

    def delete(self, email_id: str) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM emails WHERE id = ?", (email_id,))

    @staticmethod
    def _row_to_email(row: sqlite3.Row) -> Email:
        return Email(
            id=row["id"],
            sender=row["sender"],
            recipient=row["recipient"],
            subject=row["subject"],
            body=row["body"],
            category=EmailCategory(row["category"]),
            status=EmailStatus(row["status"]),
            summary=row["summary"],
            received_at=_parse_dt(row["received_at"]),
        )


class ConversationRepository:
    """CRUD operations for `conversation_messages` (conversation memory)."""

    def add(self, message: ConversationMessage) -> ConversationMessage:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO conversation_messages (id, session_id, role, content, tool_name, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    message.id,
                    message.session_id,
                    message.role.value,
                    message.content,
                    message.tool_name,
                    _iso(message.created_at),
                ),
            )
        return message

    def list_for_session(self, session_id: str, limit: int = 30) -> list[ConversationMessage]:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT * FROM conversation_messages
                WHERE session_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        messages = [self._row_to_message(r) for r in rows]
        return list(reversed(messages))

    @staticmethod
    def _row_to_message(row: sqlite3.Row) -> ConversationMessage:
        return ConversationMessage(
            id=row["id"],
            session_id=row["session_id"],
            role=MessageRole(row["role"]),
            content=row["content"],
            tool_name=row["tool_name"],
            created_at=_parse_dt(row["created_at"]),
        )


class AgentStepRepository:
    """CRUD operations for `agent_steps` (the visible reasoning trace)."""

    def add(self, step: AgentStep) -> AgentStep:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO agent_steps (id, session_id, step_type, label, detail, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (step.id, step.session_id, step.step_type, step.label, step.detail, _iso(step.created_at)),
            )
        return step

    def list_for_session(self, session_id: str, limit: int = 100) -> list[AgentStep]:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT * FROM agent_steps
                WHERE session_id = ?
                ORDER BY created_at ASC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        return [
            AgentStep(
                id=r["id"],
                session_id=r["session_id"],
                step_type=r["step_type"],
                label=r["label"],
                detail=r["detail"],
                created_at=_parse_dt(r["created_at"]),
            )
            for r in rows
        ]


class PromptTemplateRepository:
    """CRUD operations for `prompt_templates`."""

    def add(self, template: PromptTemplate) -> PromptTemplate:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO prompt_templates (id, name, description, tool, prompt, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    template.id,
                    template.name,
                    template.description,
                    template.tool,
                    template.prompt,
                    _iso(template.created_at),
                ),
            )
        return template

    def list_all(self) -> list[PromptTemplate]:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM prompt_templates ORDER BY created_at DESC").fetchall()
        return [
            PromptTemplate(
                id=r["id"],
                name=r["name"],
                description=r["description"],
                tool=r["tool"],
                prompt=r["prompt"],
                created_at=_parse_dt(r["created_at"]),
            )
            for r in rows
        ]

    def delete(self, template_id: str) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM prompt_templates WHERE id = ?", (template_id,))


class PreferenceRepository:
    """CRUD operations for `user_preferences`."""

    def set(self, preference: UserPreference) -> UserPreference:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO user_preferences (key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
                """,
                (preference.key, preference.value, _iso(preference.updated_at)),
            )
        return preference

    def get(self, key: str) -> UserPreference | None:
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM user_preferences WHERE key = ?", (key,)).fetchone()
        if row is None:
            return None
        return UserPreference(key=row["key"], value=row["value"], updated_at=_parse_dt(row["updated_at"]))

    def list_all(self) -> list[UserPreference]:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM user_preferences ORDER BY key ASC").fetchall()
        return [UserPreference(key=r["key"], value=r["value"], updated_at=_parse_dt(r["updated_at"])) for r in rows]
