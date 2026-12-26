"""HTTP-level tests for the FastAPI application.

Uses FastAPI's TestClient (backed by httpx) against a fully isolated,
temporary SQLite database (see `conftest.py`). Agent endpoints that
would call OpenAI are mocked.
"""

from __future__ import annotations

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.domain.schemas import DraftResult
from app.services.openai_service import AgentPlan, PlanStep


@pytest.fixture()
def client() -> TestClient:
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


def test_health(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_dashboard_serves_html(client: TestClient):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_inbox_crud_flow(client: TestClient):
    create_resp = client.post(
        "/api/inbox",
        json={"sender": "a@b.com", "recipient": "me@example.com", "subject": "Hi", "body": "Hello there"},
    )
    assert create_resp.status_code == 201
    email = create_resp.json()
    assert email["subject"] == "Hi"

    list_resp = client.get("/api/inbox")
    assert list_resp.status_code == 200
    assert any(e["id"] == email["id"] for e in list_resp.json())

    patch_resp = client.patch(f"/api/inbox/{email['id']}", json={"status": "read"})
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "read"

    delete_resp = client.delete(f"/api/inbox/{email['id']}")
    assert delete_resp.status_code == 204

    get_resp = client.get(f"/api/inbox/{email['id']}")
    assert get_resp.status_code == 404


def test_get_missing_email_returns_404(client: TestClient):
    response = client.get("/api/inbox/does-not-exist")
    assert response.status_code == 404


def test_list_tools(client: TestClient):
    response = client.get("/api/agent/tools")
    assert response.status_code == 200
    names = {t["name"] for t in response.json()}
    assert "draft_email" in names
    assert "translate_email" in names
    assert len(names) == 8


def test_run_agent_endpoint(client: TestClient):
    fake_plan = AgentPlan(goal="Draft", steps=[PlanStep(step="Draft it", tool="draft_email")])
    fake_draft = DraftResult(subject="Hello", body="Body text", notes="")

    with patch("app.agent.planner.create_plan", return_value=fake_plan), patch(
        "app.agent.tools.draft_email.create_structured", return_value=fake_draft
    ):
        response = client.post(
            "/api/agent/run",
            json={"session_id": "api-test", "instruction": "Draft a welcome email", "preferred_tool": "draft_email"},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["structured_result"]["subject"] == "Hello"
    assert len(body["steps"]) == 4


def test_history_endpoints_after_agent_run(client: TestClient):
    fake_plan = AgentPlan(goal="Draft", steps=[PlanStep(step="Draft it", tool="draft_email")])
    fake_draft = DraftResult(subject="Hello", body="Body text", notes="")

    with patch("app.agent.planner.create_plan", return_value=fake_plan), patch(
        "app.agent.tools.draft_email.create_structured", return_value=fake_draft
    ):
        client.post(
            "/api/agent/run",
            json={"session_id": "history-test", "instruction": "Draft something", "preferred_tool": "draft_email"},
        )

    conv_resp = client.get("/api/history/history-test/conversation")
    assert conv_resp.status_code == 200
    assert len(conv_resp.json()) >= 2  # user turn + assistant turn

    steps_resp = client.get("/api/history/history-test/steps")
    assert steps_resp.status_code == 200
    assert len(steps_resp.json()) == 4


def test_templates_crud_flow(client: TestClient):
    create_resp = client.post(
        "/api/templates",
        json={"name": "Test template", "description": "desc", "tool": "draft_email", "prompt": "Do the thing"},
    )
    assert create_resp.status_code == 201
    template = create_resp.json()

    list_resp = client.get("/api/templates")
    assert any(t["id"] == template["id"] for t in list_resp.json())

    delete_resp = client.delete(f"/api/templates/{template['id']}")
    assert delete_resp.status_code == 204


def test_preferences_roundtrip(client: TestClient):
    put_resp = client.put("/api/settings/preferences", json={"key": "tone", "value": "friendly"})
    assert put_resp.status_code == 200
    assert put_resp.json()["value"] == "friendly"

    list_resp = client.get("/api/settings/preferences")
    assert any(p["key"] == "tone" and p["value"] == "friendly" for p in list_resp.json())


def test_status_endpoint(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    # The real check contacts OpenAI; tests/test_connectivity.py covers it.
    monkeypatch.setattr("app.api.routes_settings.check_openai_connectivity", lambda: True)
    response = client.get("/api/settings/status")
    assert response.status_code == 200
    body = response.json()
    assert "openai_configured" in body
    assert "model" in body
    assert body["openai_reachable"] is True
