"""Tool: translate an email into a target language."""

from __future__ import annotations

from app.agent.tools.base import ToolContext, ToolResult
from app.domain.schemas import TranslationResult
from app.services.openai_service import create_structured

DESCRIPTION = "Translate an email into a target language, preserving tone and formatting."


def run(ctx: ToolContext) -> ToolResult:
    system_prompt = (
        f"You are a professional translator. Translate the email below into {ctx.target_language}. "
        "Preserve tone, formatting, and any names or figures exactly. Detect the source language."
    )
    user_prompt = f"Subject: {ctx.email_subject}\nBody:\n{ctx.email_body or ctx.instruction}"
    result: TranslationResult = create_structured(
        system_prompt=system_prompt, user_prompt=user_prompt, schema=TranslationResult
    )
    return ToolResult(
        summary=f"Translated to {ctx.target_language} (detected source: {result.source_language_detected})",
        data=result.model_dump(),
    )
