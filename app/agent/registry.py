"""
Tool registry.

A single, explicit map from tool name to its `ToolSpec`. Kept separate
from the individual tool modules so the planner and executor can both
depend on one lightweight import without triggering the whole tools
package.
"""

from __future__ import annotations

from app.agent.tools import (
    categorize_email,
    draft_email,
    extract_action_items,
    grammar_correction,
    reply_email,
    summarize_email,
    tone_improvement,
    translate_email,
)
from app.agent.tools.base import ToolSpec

TOOL_REGISTRY: dict[str, ToolSpec] = {
    "draft_email": ToolSpec("draft_email", draft_email.DESCRIPTION, draft_email.run),
    "reply_email": ToolSpec("reply_email", reply_email.DESCRIPTION, reply_email.run),
    "summarize_email": ToolSpec("summarize_email", summarize_email.DESCRIPTION, summarize_email.run),
    "categorize_email": ToolSpec("categorize_email", categorize_email.DESCRIPTION, categorize_email.run),
    "grammar_correction": ToolSpec("grammar_correction", grammar_correction.DESCRIPTION, grammar_correction.run),
    "tone_improvement": ToolSpec("tone_improvement", tone_improvement.DESCRIPTION, tone_improvement.run),
    "translate_email": ToolSpec("translate_email", translate_email.DESCRIPTION, translate_email.run),
    "extract_action_items": ToolSpec(
        "extract_action_items", extract_action_items.DESCRIPTION, extract_action_items.run
    ),
}


def available_tool_names() -> list[str]:
    return list(TOOL_REGISTRY.keys())


def describe_tools() -> str:
    return "\n".join(f"- {spec.name}: {spec.description}" for spec in TOOL_REGISTRY.values())
