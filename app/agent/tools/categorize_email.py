"""Tool: categorize an email into a fixed set of labels."""

from __future__ import annotations

from app.agent.tools.base import ToolContext, ToolResult
from app.domain.schemas import CategoryResult
from app.services.openai_service import create_structured

DESCRIPTION = "Categorize an email as work, personal, finance, marketing, support, urgent, spam, or other."


def run(ctx: ToolContext) -> ToolResult:
    system_prompt = (
        "You are an email triage assistant. Classify the email into exactly one of: "
        "work, personal, finance, marketing, support, urgent, spam, other. "
        "Give a confidence score between 0 and 1 and a one-sentence reason."
    )
    user_prompt = f"Subject: {ctx.email_subject}\nBody:\n{ctx.email_body}"
    result: CategoryResult = create_structured(
        system_prompt=system_prompt, user_prompt=user_prompt, schema=CategoryResult
    )
    return ToolResult(
        summary=f"Categorized as '{result.category.value}' ({result.confidence:.0%} confidence)",
        data=result.model_dump(mode="json"),
    )
