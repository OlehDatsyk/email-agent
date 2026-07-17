"""Unit tests for individual agent tools.

Each tool's OpenAI call is mocked so these tests run offline and
verify the tool's prompt construction and result mapping, not the
model's actual output quality.
"""

from __future__ import annotations

from unittest.mock import patch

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
from app.agent.tools.base import ToolContext
from app.domain.models import EmailCategory
from app.domain.schemas import (
    ActionItemsResult,
    CategoryResult,
    DraftResult,
    SummaryResult,
    TranslationResult,
)


def make_ctx(**overrides) -> ToolContext:
    defaults = dict(
        instruction="Draft a follow-up email",
        email_subject="Q3 proposal",
        email_body="Please review the pricing section.",
        tone="professional",
        language="English",
        target_language="Spanish",
        preferences_text="(none)",
    )
    defaults.update(overrides)
    return ToolContext(**defaults)


def test_draft_email_tool():
    fake = DraftResult(subject="Following up", body="Hi there,\n\nJust checking in.", notes="")
    with patch("app.agent.tools.draft_email.create_structured", return_value=fake) as mock_call:
        result = draft_email.run(make_ctx())
    assert result.data["subject"] == "Following up"
    assert "Drafted email" in result.summary
    mock_call.assert_called_once()


def test_reply_email_tool():
    fake = DraftResult(subject="Re: Q3 proposal", body="Thanks for sending this over.", notes="")
    with patch("app.agent.tools.reply_email.create_structured", return_value=fake):
        result = reply_email.run(make_ctx())
    assert result.data["subject"].startswith("Re:")


def test_summarize_email_tool():
    fake = SummaryResult(summary="Short summary.", key_points=["Point one", "Point two"])
    with patch("app.agent.tools.summarize_email.create_structured", return_value=fake):
        result = summarize_email.run(make_ctx())
    assert result.summary == "Short summary."
    assert len(result.data["key_points"]) == 2


def test_categorize_email_tool():
    fake = CategoryResult(category=EmailCategory.FINANCE, confidence=0.87, reasoning="Mentions invoice")
    with patch("app.agent.tools.categorize_email.create_structured", return_value=fake):
        result = categorize_email.run(make_ctx())
    assert "finance" in result.summary
    assert result.data["category"] == "finance"


def test_grammar_correction_tool():
    fake = DraftResult(subject="Q3 proposal", body="Corrected body text.", notes="Fixed 2 typos")
    with patch("app.agent.tools.grammar_correction.create_structured", return_value=fake):
        result = grammar_correction.run(make_ctx())
    assert result.data["body"] == "Corrected body text."


def test_tone_improvement_tool():
    fake = DraftResult(subject="Q3 proposal", body="A more formal version.", notes="")
    with patch("app.agent.tools.tone_improvement.create_structured", return_value=fake):
        result = tone_improvement.run(make_ctx(tone="formal"))
    assert "formal" in result.summary


def test_translate_email_tool():
    fake = TranslationResult(
        translated_subject="Propuesta Q3", translated_body="Por favor revise...", source_language_detected="English"
    )
    with patch("app.agent.tools.translate_email.create_structured", return_value=fake):
        result = translate_email.run(make_ctx(target_language="Spanish"))
    assert "Spanish" in result.summary
    assert result.data["translated_subject"] == "Propuesta Q3"


def test_extract_action_items_tool():
    fake = ActionItemsResult(action_items=["Review pricing section"], deadlines=["Friday EOD"])
    with patch("app.agent.tools.extract_action_items.create_structured", return_value=fake):
        result = extract_action_items.run(make_ctx())
    assert "1 action item" in result.summary
    assert result.data["deadlines"] == ["Friday EOD"]
