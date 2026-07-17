"""Tests for the planner and executor (the agent's core loop).

All OpenAI calls are mocked so these tests exercise the planning ->
tool-resolution -> execution -> memory pipeline without network
access.
"""

from __future__ import annotations

from unittest.mock import patch

from app.agent.executor import AgentExecutor
from app.agent.planner import resolve_tool
from app.domain.schemas import AgentRunRequest, DraftResult
from app.services.openai_service import AgentPlan, PlanStep


def test_resolve_tool_prefers_explicit_preference():
    plan = AgentPlan(goal="test", steps=[PlanStep(step="draft", tool="draft_email")])
    tool = resolve_tool(plan=plan, instruction="anything", preferred_tool="summarize_email")
    assert tool == "summarize_email"


def test_resolve_tool_uses_plan_step_tool():
    plan = AgentPlan(goal="test", steps=[PlanStep(step="categorize this", tool="categorize_email")])
    tool = resolve_tool(plan=plan, instruction="categorize this email", preferred_tool=None)
    assert tool == "categorize_email"


def test_resolve_tool_falls_back_to_keyword_heuristic():
    plan = AgentPlan(goal="test", steps=[PlanStep(step="do something", tool=None)])
    tool = resolve_tool(plan=plan, instruction="please translate this email to French", preferred_tool=None)
    assert tool == "translate_email"


def test_resolve_tool_defaults_to_draft_email():
    plan = AgentPlan(goal="test", steps=[PlanStep(step="do something", tool=None)])
    tool = resolve_tool(plan=plan, instruction="hello there", preferred_tool=None)
    assert tool == "draft_email"


def test_executor_run_end_to_end():
    fake_plan = AgentPlan(
        goal="Draft a follow-up",
        steps=[PlanStep(step="Draft the email", tool="draft_email", reason="user asked to draft")],
    )
    fake_draft = DraftResult(subject="Following up", body="Hi,\n\nChecking in.", notes="")

    with patch("app.agent.planner.create_plan", return_value=fake_plan), patch(
        "app.agent.tools.draft_email.create_structured", return_value=fake_draft
    ):
        executor = AgentExecutor()
        request = AgentRunRequest(session_id="pytest-session", instruction="Draft a follow-up email to Maria")
        response = executor.run(request)

    assert response.session_id == "pytest-session"
    assert response.structured_result["subject"] == "Following up"
    step_types = [s.step_type for s in response.steps]
    assert step_types == ["plan", "tool_call", "tool_result", "final"]


def test_executor_run_streaming_yields_expected_events():
    fake_plan = AgentPlan(goal="Summarize", steps=[PlanStep(step="Summarize it", tool="summarize_email")])
    from app.domain.schemas import SummaryResult

    fake_summary = SummaryResult(summary="A short summary.", key_points=["a", "b"])

    with patch("app.agent.planner.create_plan", return_value=fake_plan), patch(
        "app.agent.tools.summarize_email.create_structured", return_value=fake_summary
    ):
        executor = AgentExecutor()
        request = AgentRunRequest(
            session_id="pytest-stream", instruction="Summarize this", preferred_tool="summarize_email"
        )
        events = list(executor.run_streaming(request))

    event_types = [e.event for e in events]
    assert "plan" in event_types
    assert "tool_call" in event_types
    assert "final" in event_types


def test_executor_handles_tool_failure_gracefully():
    fake_plan = AgentPlan(goal="Draft", steps=[PlanStep(step="Draft it", tool="draft_email")])

    with patch("app.agent.planner.create_plan", return_value=fake_plan), patch(
        "app.agent.tools.draft_email.create_structured", side_effect=RuntimeError("model unavailable")
    ):
        executor = AgentExecutor()
        request = AgentRunRequest(session_id="pytest-fail", instruction="Draft something")
        response = executor.run(request)

    assert "error" in response.final_answer.lower()
    assert response.structured_result is None
