"""Tests for the ConcurrencyLimits resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import httpx2
import pytest
import respx

from triggerdev._pagination import SyncOffsetPage
from triggerdev.types.concurrency_limits import (
    ConcurrencyLimitKeyObject,
    ConcurrencyLimitObject,
)

if TYPE_CHECKING:
    from triggerdev import Client

LIMIT_JSON: dict[str, Any] = {
    "id": "cl_1234",
    "name": "openai",
    "perKey": {"current": 2, "base": 5, "override": None, "overriddenAt": None},
    "total": {"current": 8, "base": 10, "override": None, "overriddenAt": None},
    "running": 8,
    "queued": 3,
    "paused": False,
}

KEY_LIMIT_JSON: dict[str, Any] = {
    "name": "openai",
    "concurrencyKey": "user_42",
    "perKey": {"current": 1, "base": 5, "override": 3, "expiresAt": "2024-02-01T00:00:00Z"},
    "running": 1,
    "paused": False,
}


class TestConcurrencyLimitsList:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/concurrency-limits").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [LIMIT_JSON],
                    "pagination": {"currentPage": 1, "totalPages": 1, "count": 1},
                },
            )
        )
        result = client.concurrency_limits.list()
        assert isinstance(result, SyncOffsetPage)
        assert len(result.data) == 1
        assert result.data[0].id == "cl_1234"
        assert result.data[0].name == "openai"
        assert route.called

    @respx.mock
    def test_list_with_pagination(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/concurrency-limits").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        client.concurrency_limits.list(page=2, per_page=10)
        url = str(route.calls[0].request.url)
        assert "page=2" in url
        assert "perPage=10" in url

    @respx.mock
    def test_list_nullable_data(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/concurrency-limits").mock(
            return_value=httpx2.Response(200, json={"data": None, "pagination": None})
        )
        result = client.concurrency_limits.list()
        assert result.data == []


class TestConcurrencyLimitsRetrieve:
    @respx.mock
    def test_retrieve_limit(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/concurrency-limits/openai").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        result = client.concurrency_limits.retrieve("openai")
        assert isinstance(result, ConcurrencyLimitObject)
        assert result.name == "openai"
        assert route.called

    @respx.mock
    def test_retrieve_key(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/concurrency-limits/openai").mock(
            return_value=httpx2.Response(200, json=KEY_LIMIT_JSON)
        )
        result = client.concurrency_limits.retrieve("openai", concurrency_key="user_42")
        assert isinstance(result, ConcurrencyLimitKeyObject)
        assert result.concurrency_key == "user_42"
        url = str(route.calls[0].request.url)
        assert "concurrencyKey=user_42" in url

    @respx.mock
    def test_retrieve_url_encodes_path(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/concurrency-limits/task%2Fmy-task").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        client.concurrency_limits.retrieve("task/my-task")
        assert route.called


class TestConcurrencyLimitsOverride:
    @respx.mock
    def test_override_bounds_total(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/override").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        result = client.concurrency_limits.override("openai", total=50)
        assert isinstance(result, ConcurrencyLimitObject)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["total"] == 50
        assert "concurrencyKey" not in parsed

    @respx.mock
    def test_override_bounds_per_key(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/override").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        client.concurrency_limits.override("openai", per_key=10)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["perKey"] == 10

    @respx.mock
    def test_override_bounds_both(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/override").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        client.concurrency_limits.override("openai", per_key=5, total=20)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["perKey"] == 5
        assert parsed["total"] == 20

    @respx.mock
    def test_override_per_key_cap(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/override").mock(
            return_value=httpx2.Response(200, json=KEY_LIMIT_JSON)
        )
        result = client.concurrency_limits.override("openai", concurrency_key="user_42", per_key=3)
        assert isinstance(result, ConcurrencyLimitKeyObject)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["concurrencyKey"] == "user_42"
        assert parsed["perKey"] == 3

    @respx.mock
    def test_override_per_key_cap_with_ttl(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/override").mock(
            return_value=httpx2.Response(200, json=KEY_LIMIT_JSON)
        )
        client.concurrency_limits.override("openai", concurrency_key="user_42", per_key=3, ttl="7d")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["ttl"] == "7d"

    def test_override_bounds_requires_at_least_one(self, client: Client) -> None:
        with pytest.raises(ValueError, match="at least one of per_key or total"):
            client.concurrency_limits.override("openai")

    def test_override_per_key_cap_requires_per_key(self, client: Client) -> None:
        with pytest.raises(ValueError, match="per_key is required"):
            client.concurrency_limits.override("openai", concurrency_key="user_42")

    def test_override_per_key_cap_rejects_total(self, client: Client) -> None:
        with pytest.raises(ValueError, match="total cannot be provided"):
            client.concurrency_limits.override("openai", concurrency_key="user_42", per_key=3, total=50)

    @respx.mock
    def test_override_url_encodes_path(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/task%2Fmy-task/override").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        client.concurrency_limits.override("task/my-task", total=10)
        assert route.called


class TestConcurrencyLimitsPause:
    @respx.mock
    def test_pause(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/pause").mock(
            return_value=httpx2.Response(200, json={**LIMIT_JSON, "paused": True})
        )
        result = client.concurrency_limits.pause("openai", action="pause")
        assert isinstance(result, ConcurrencyLimitObject)
        assert result.paused is True
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["action"] == "pause"

    @respx.mock
    def test_resume(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/pause").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        result = client.concurrency_limits.pause("openai", action="resume")
        assert isinstance(result, ConcurrencyLimitObject)
        assert route.called

    @respx.mock
    def test_pause_url_encodes_path(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/task%2Fmy-task/pause").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        client.concurrency_limits.pause("task/my-task", action="pause")
        assert route.called


class TestConcurrencyLimitsReset:
    @respx.mock
    def test_reset_limit(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/reset").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        result = client.concurrency_limits.reset("openai")
        assert isinstance(result, ConcurrencyLimitObject)
        assert route.called

    @respx.mock
    def test_reset_key(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/reset").mock(
            return_value=httpx2.Response(200, json=KEY_LIMIT_JSON)
        )
        result = client.concurrency_limits.reset("openai", concurrency_key="user_42")
        assert isinstance(result, ConcurrencyLimitKeyObject)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["concurrencyKey"] == "user_42"

    @respx.mock
    def test_reset_url_encodes_path(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/task%2Fmy-task/reset").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        client.concurrency_limits.reset("task/my-task")
        assert route.called
