"""Tool: fix grammar, spelling, and punctuation without changing tone."""

from __future__ import annotations

from app.agent.tools.base import ToolContext, ToolResult
from app.domain.schemas import DraftResult
from app.services.openai_service import create_structured

DESCRIPTION = "Correct grammar, spelling, and punctuation in an email without changing its meaning or tone."


def run(ctx: ToolContext) -> ToolResult:
    system_prompt = (
        "You are a meticulous copy editor. Correct grammar, spelling, and punctuation errors in "
        "the email below. Preserve the author's meaning, tone, and voice as closely as possible. "
        "Do not rewrite sentences unless necessary to fix an error."
    )
    user_prompt = (
        f"Subject: {ctx.email_subject}\n"
        f"Body:\n{ctx.email_body or ctx.instruction}"
    )
    result: DraftResult = create_structured(
        system_prompt=system_prompt, user_prompt=user_prompt, schema=DraftResult
    )
    return ToolResult(summary="Grammar and spelling corrected", data=result.model_dump())
