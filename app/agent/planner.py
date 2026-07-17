"""
Agent planner.

Turns a user instruction into an `AgentPlan` (goal + ordered steps),
then resolves which concrete tool from the registry should actually be
executed. Tool selection prefers, in order: an explicit
`preferred_tool` from the request, a tool name mentioned in the plan's
steps, and finally a keyword heuristic over the instruction text as a
safety net if the model's plan didn't name a registered tool.
"""

from __future__ import annotations

from app.agent.registry import TOOL_REGISTRY, available_tool_names
from app.core.logging import get_logger
from app.services.openai_service import AgentPlan, create_plan

logger = get_logger(__name__)

_KEYWORD_HINTS: dict[str, tuple[str, ...]] = {
    "reply_email": ("reply", "respond to", "answer this email"),
    "summarize_email": ("summarize", "summarise", "tl;dr", "digest"),
    "categorize_email": ("categorize", "categorise", "classify", "label"),
    "grammar_correction": ("grammar", "spelling", "typo", "proofread"),
    "tone_improvement": ("tone", "formal", "friendlier", "polite", "assertive"),
    "translate_email": ("translate", "in spanish", "in french", "in german", "language"),
    "extract_action_items": ("action item", "to-do", "todo", "deadline", "tasks"),
    "draft_email": ("draft", "write an email", "compose"),
}


def build_plan(*, instruction: str, context: str) -> AgentPlan:
    """Ask the model for a short plan; fall back to a single-step plan on error."""
    try:
        return create_plan(instruction=instruction, context=context, available_tools=available_tool_names())
    except Exception:  # noqa: BLE001 - resilience: planning must never crash the agent
        logger.exception("Planning call failed, falling back to single-step plan")
        from app.services.openai_service import PlanStep

        return AgentPlan(
            goal=instruction,
            steps=[PlanStep(step="Handle the instruction directly", tool=None, reason="fallback plan")],
        )


def resolve_tool(*, plan: AgentPlan, instruction: str, preferred_tool: str | None) -> str:
    """Decide which registered tool to execute for this run."""
    if preferred_tool and preferred_tool in TOOL_REGISTRY:
        return preferred_tool

    for step in plan.steps:
        if step.tool and step.tool in TOOL_REGISTRY:
            return step.tool

    lowered = instruction.lower()
    for tool_name, keywords in _KEYWORD_HINTS.items():
        if any(keyword in lowered for keyword in keywords):
            return tool_name

    return "draft_email"
