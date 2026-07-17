"""Tool: rewrite an email in a different tone (e.g. more formal, friendlier)."""

from __future__ import annotations

from app.agent.tools.base import ToolContext, ToolResult
from app.domain.schemas import DraftResult
from app.services.openai_service import create_structured

DESCRIPTION = "Rewrite an email to match a target tone (e.g. more formal, friendlier, more assertive)."


def run(ctx: ToolContext) -> ToolResult:
    system_prompt = (
        f"You are an expert editor. Rewrite the email below so its tone becomes clearly '{ctx.tone}', "
        "while preserving the original meaning and all factual content."
    )
    user_prompt = (
        f"Subject: {ctx.email_subject}\n"
        f"Body:\n{ctx.email_body or ctx.instruction}\n\n"
        f"Additional instruction: {ctx.instruction}"
    )
    result: DraftResult = create_structured(
        system_prompt=system_prompt, user_prompt=user_prompt, schema=DraftResult
    )
    return ToolResult(summary=f"Rewrote email in a '{ctx.tone}' tone", data=result.model_dump())
