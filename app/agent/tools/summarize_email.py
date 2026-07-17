"""Tool: summarize an email into a short digest with key points."""

from __future__ import annotations

from app.agent.tools.base import ToolContext, ToolResult
from app.domain.schemas import SummaryResult
from app.services.openai_service import create_structured

DESCRIPTION = "Summarize an email into a concise digest with key points."


def run(ctx: ToolContext) -> ToolResult:
    system_prompt = (
        "You are an expert at summarizing emails. Produce a concise, faithful summary and a "
        "short bullet list of key points. Do not add information that isn't in the email."
    )
    user_prompt = (
        f"Subject: {ctx.email_subject}\n"
        f"Body:\n{ctx.email_body}\n\n"
        f"Additional instruction: {ctx.instruction}"
    )
    result: SummaryResult = create_structured(
        system_prompt=system_prompt, user_prompt=user_prompt, schema=SummaryResult
    )
    return ToolResult(summary=result.summary, data=result.model_dump())
