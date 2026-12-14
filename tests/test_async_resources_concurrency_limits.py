"""Tests for async ConcurrencyLimits resource."""

from __future__ import annotations

import json
from typing import Any

import httpx2
import pytest
import respx

from triggerdev import AsyncClient
from triggerdev._pagination import AsyncOffsetPage
from triggerdev.types.concurrency_limits import (
    ConcurrencyLimitKeyObject,
    ConcurrencyLimitObject,
)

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


class TestAsyncConcurrencyLimitsList:
    @respx.mock
    async def test_list_basic(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/concurrency-limits").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [LIMIT_JSON],
                    "pagination": {"currentPage": 1, "totalPages": 1, "count": 1},
                },
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.concurrency_limits.list()
        assert isinstance(result, AsyncOffsetPage)
        assert len(result.data) == 1
        assert result.data[0].name == "openai"
        assert route.called

    @respx.mock
    async def test_list_with_pagination(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/concurrency-limits").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.concurrency_limits.list(page=2, per_page=10)
        url = str(route.calls[0].request.url)
        assert "page=2" in url
        assert "perPage=10" in url


class TestAsyncConcurrencyLimitsRetrieve:
    @respx.mock
    async def test_retrieve_limit(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/concurrency-limits/openai").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.concurrency_limits.retrieve("openai")
        assert isinstance(result, ConcurrencyLimitObject)
        assert route.called

    @respx.mock
    async def test_retrieve_key(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/concurrency-limits/openai").mock(
            return_value=httpx2.Response(200, json=KEY_LIMIT_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.concurrency_limits.retrieve("openai", concurrency_key="user_42")
        assert isinstance(result, ConcurrencyLimitKeyObject)
        url = str(route.calls[0].request.url)
        assert "concurrencyKey=user_42" in url


class TestAsyncConcurrencyLimitsOverride:
    @respx.mock
    async def test_override_bounds(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/override").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.concurrency_limits.override("openai", total=50)
        assert isinstance(result, ConcurrencyLimitObject)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["total"] == 50

    @respx.mock
    async def test_override_per_key_cap(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/override").mock(
            return_value=httpx2.Response(200, json=KEY_LIMIT_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.concurrency_limits.override("openai", concurrency_key="user_42", per_key=3)
        assert isinstance(result, ConcurrencyLimitKeyObject)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["concurrencyKey"] == "user_42"

    async def test_override_bounds_requires_at_least_one(self) -> None:
        async with AsyncClient(api_key="sk_test") as client:
            with pytest.raises(ValueError, match="at least one of per_key or total"):
                await client.concurrency_limits.override("openai")

    async def test_override_per_key_cap_rejects_total(self) -> None:
        async with AsyncClient(api_key="sk_test") as client:
            with pytest.raises(ValueError, match="total cannot be provided"):
                await client.concurrency_limits.override("openai", concurrency_key="user_42", per_key=3, total=50)


class TestAsyncConcurrencyLimitsPause:
    @respx.mock
    async def test_pause(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/pause").mock(
            return_value=httpx2.Response(200, json={**LIMIT_JSON, "paused": True})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.concurrency_limits.pause("openai", action="pause")
        assert isinstance(result, ConcurrencyLimitObject)
        assert result.paused is True
        assert route.called


class TestAsyncConcurrencyLimitsReset:
    @respx.mock
    async def test_reset_limit(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/reset").mock(
            return_value=httpx2.Response(200, json=LIMIT_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.concurrency_limits.reset("openai")
        assert isinstance(result, ConcurrencyLimitObject)
        assert route.called

    @respx.mock
    async def test_reset_key(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/concurrency-limits/openai/reset").mock(
            return_value=httpx2.Response(200, json=KEY_LIMIT_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.concurrency_limits.reset("openai", concurrency_key="user_42")
        assert isinstance(result, ConcurrencyLimitKeyObject)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["concurrencyKey"] == "user_42"
