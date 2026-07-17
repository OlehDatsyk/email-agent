"""Tool: draft a reply to an existing email."""

from __future__ import annotations

from app.agent.tools.base import ToolContext, ToolResult
from app.domain.schemas import DraftResult
from app.services.openai_service import create_structured

DESCRIPTION = "Draft a reply to an existing email, addressing its content directly."


def run(ctx: ToolContext) -> ToolResult:
    system_prompt = (
        "You are an expert email writing assistant. Write a reply to the original email below, "
        f"in a {ctx.tone} tone, written in {ctx.language}. Directly address the sender's points. "
        "Keep it concise, and prefix the subject with 'Re:' if appropriate."
    )
    user_prompt = (
        f"Original email subject: {ctx.email_subject}\n"
        f"Original email body:\n{ctx.email_body}\n\n"
        f"Reply instruction: {ctx.instruction}\n\n"
        f"User preferences:\n{ctx.preferences_text or '(none)'}"
    )
    result: DraftResult = create_structured(
        system_prompt=system_prompt, user_prompt=user_prompt, schema=DraftResult
    )
    return ToolResult(summary=f"Drafted reply: \"{result.subject}\"", data=result.model_dump())
