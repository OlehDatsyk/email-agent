"""
Prompt template service.

Handles the "Prompt Templates" dashboard tab: reusable prompt snippets
tied to a specific tool, which the Compose view can load to pre-fill a
request to the agent.
"""

from __future__ import annotations

from app.core.logging import get_logger
from app.domain.models import PromptTemplate
from app.domain.schemas import PromptTemplateCreate
from app.infrastructure.repositories import PromptTemplateRepository

logger = get_logger(__name__)

_DEFAULT_TEMPLATES: list[PromptTemplateCreate] = [
    PromptTemplateCreate(
        name="Polite follow-up",
        description="Nudge someone who hasn't replied yet, without sounding pushy.",
        tool="draft_email",
        prompt="Write a polite follow-up email checking on the status of {{topic}}, referencing that I first reached out on {{date}}.",
    ),
    PromptTemplateCreate(
        name="Decline a meeting",
        description="Politely decline a meeting invite and suggest an alternative.",
        tool="reply_email",
        prompt="Reply declining this meeting invite, explaining a scheduling conflict, and propose two alternative times.",
    ),
    PromptTemplateCreate(
        name="Summarize long thread",
        description="Condense a long email thread into the key facts.",
        tool="summarize_email",
        prompt="Summarize this email thread into the key decisions, open questions, and action items.",
    ),
    PromptTemplateCreate(
        name="Make it more formal",
        description="Improve the tone of a casual draft for a professional audience.",
        tool="tone_improvement",
        prompt="Rewrite this email in a more formal, professional tone suitable for a client.",
    ),
]


class TemplateService:
    """CRUD for reusable prompt templates."""

    def __init__(self) -> None:
        self._repo = PromptTemplateRepository()

    def list_templates(self) -> list[PromptTemplate]:
        return self._repo.list_all()

    def create_template(self, payload: PromptTemplateCreate) -> PromptTemplate:
        template = PromptTemplate(
            name=payload.name,
            description=payload.description,
            tool=payload.tool,
            prompt=payload.prompt,
        )
        self._repo.add(template)
        return template

    def delete_template(self, template_id: str) -> None:
        self._repo.delete(template_id)

    def seed_defaults_if_empty(self) -> None:
        if self._repo.list_all():
            return
        logger.info("Seeding default prompt templates")
        for payload in _DEFAULT_TEMPLATES:
            self.create_template(payload)
