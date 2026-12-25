"""check_openai_connectivity asks OpenAI, through the real SDK, on a fake transport."""

from __future__ import annotations

import httpx
import pytest
from openai import OpenAI

from app.agent import executor


@pytest.fixture
def use_transport(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(executor, "_connectivity_cache", None, raising=False)
    requests: list[httpx.Request] = []

    def install(handler) -> list[httpx.Request]:
        def record(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            return handler(request)

        client = OpenAI(api_key="sk-test", http_client=httpx.Client(transport=httpx.MockTransport(record)))
        monkeypatch.setattr(executor, "get_client", lambda: client)
        return requests

    return install


def _error(status: int) -> httpx.Response:
    return httpx.Response(status, json={"error": {"message": "nope", "type": "invalid_request_error"}})


def test_valid_key_is_reachable(use_transport):
    model = {"id": "gpt-4.1-mini", "object": "model", "created": 0, "owned_by": "openai"}
    requests = use_transport(lambda r: httpx.Response(200, json=model))

    assert executor.check_openai_connectivity() is True
    assert requests[0].url.path == "/v1/models/gpt-4.1-mini"


def test_rejected_key_is_unreachable(use_transport):
    use_transport(lambda r: _error(401))

    assert executor.check_openai_connectivity() is False


def test_network_failure_is_unreachable(use_transport):
    def fail(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no route to host", request=request)

    use_transport(fail)

    assert executor.check_openai_connectivity() is False


def test_key_without_model_read_permission_is_still_reachable(use_transport):
    use_transport(lambda r: _error(403))

    assert executor.check_openai_connectivity() is True


def test_result_is_cached_between_polls(use_transport):
    requests = use_transport(lambda r: _error(401))

    assert executor.check_openai_connectivity() is False
    assert executor.check_openai_connectivity() is False
    assert len(requests) == 1


def test_missing_key_skips_the_request(use_transport, monkeypatch: pytest.MonkeyPatch):
    requests = use_transport(lambda r: _error(401))
    monkeypatch.setattr(executor, "get_settings", lambda: type("S", (), {"is_configured": False})())

    assert executor.check_openai_connectivity() is False
    assert requests == []
