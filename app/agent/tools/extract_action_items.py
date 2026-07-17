"""Tool: extract action items and deadlines from an email."""

from __future__ import annotations

from app.agent.tools.base import ToolContext, ToolResult
from app.domain.schemas import ActionItemsResult
from app.services.openai_service import create_structured

DESCRIPTION = "Extract concrete action items and any deadlines mentioned in an email."


def run(ctx: ToolContext) -> ToolResult:
    system_prompt = (
        "You extract concrete, actionable tasks from emails. List only real action items "
        "(things someone needs to do), and separately list any dates or deadlines mentioned. "
        "If there are none, return empty lists."
    )
    user_prompt = f"Subject: {ctx.email_subject}\nBody:\n{ctx.email_body or ctx.instruction}"
    result: ActionItemsResult = create_structured(
        system_prompt=system_prompt, user_prompt=user_prompt, schema=ActionItemsResult
    )
    count = len(result.action_items)
    return ToolResult(summary=f"Extracted {count} action item(s)", data=result.model_dump())
