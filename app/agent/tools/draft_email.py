"""Tool: draft a brand new email from an instruction."""

from __future__ import annotations

from app.agent.tools.base import ToolContext, ToolResult
from app.domain.schemas import DraftResult
from app.services.openai_service import create_structured

DESCRIPTION = "Draft a brand new email from scratch based on the user's instruction."


def run(ctx: ToolContext) -> ToolResult:
    system_prompt = (
        "You are an expert email writing assistant. Draft a complete, ready-to-send email "
        f"in a {ctx.tone} tone, written in {ctx.language}. Respect any user preferences given. "
        "Keep it concise and well structured, with a clear subject line."
    )
    user_prompt = (
        f"Instruction: {ctx.instruction}\n\n"
        f"User preferences:\n{ctx.preferences_text or '(none)'}"
    )
    result: DraftResult = create_structured(
        system_prompt=system_prompt, user_prompt=user_prompt, schema=DraftResult
    )
    return ToolResult(summary=f"Drafted email: \"{result.subject}\"", data=result.model_dump())
