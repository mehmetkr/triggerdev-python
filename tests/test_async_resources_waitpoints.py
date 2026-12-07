"""Tests for async Waitpoints resource."""

from __future__ import annotations

from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev._pagination import AsyncCursorPage
from triggerdev.types.waitpoints import (
    CompleteWaitpointTokenResponse,
    CreateWaitpointTokenResponse,
    WaitpointTokenObject,
)

TOKEN_JSON: dict[str, Any] = {
    "id": "wp_1234",
    "url": "https://api.trigger.dev/waitpoints/wp_1234",
    "status": "WAITING",
    "idempotencyKey": "idem-1",
    "tags": ["tag1"],
    "createdAt": "2024-01-01T00:00:00Z",
}

CREATE_TOKEN_JSON: dict[str, Any] = {
    "id": "wp_1234",
    "isCached": False,
    "url": "https://api.trigger.dev/waitpoints/wp_1234",
}

COMPLETE_TOKEN_JSON: dict[str, Any] = {
    "success": True,
}


class TestAsyncWaitpointsCreateToken:
    @respx.mock
    async def test_create_token(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens").mock(
            return_value=httpx2.Response(200, json=CREATE_TOKEN_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.waitpoints.create_token()
        assert isinstance(result, CreateWaitpointTokenResponse)
        assert route.called


class TestAsyncWaitpointsListTokens:
    @respx.mock
    async def test_list_tokens(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/waitpoints/tokens").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [TOKEN_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.waitpoints.list_tokens()
        assert isinstance(result, AsyncCursorPage)
        assert route.called


class TestAsyncWaitpointsCompleteTokenCallback:
    @respx.mock
    async def test_complete_token_callback(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens/wp_1234/callback/hash123").mock(
            return_value=httpx2.Response(200, json=COMPLETE_TOKEN_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.waitpoints.complete_token_callback("wp_1234", "hash123", body={"data": "value"})
        assert isinstance(result, CompleteWaitpointTokenResponse)

    @respx.mock
    async def test_complete_token_callback_no_auth_header(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens/wp_1234/callback/hash123").mock(
            return_value=httpx2.Response(200, json=COMPLETE_TOKEN_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.waitpoints.complete_token_callback("wp_1234", "hash123")
        assert "authorization" not in {k.lower() for k in route.calls[0].request.headers}


class TestAsyncWaitpointsCompleteToken:
    @respx.mock
    async def test_complete_token(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens/wp_1234/complete").mock(
            return_value=httpx2.Response(200, json=COMPLETE_TOKEN_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.waitpoints.complete_token("wp_1234")
        assert isinstance(result, CompleteWaitpointTokenResponse)


class TestAsyncWaitpointsRetrieveToken:
    @respx.mock
    async def test_retrieve_token(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/waitpoints/tokens/wp_1234").mock(
            return_value=httpx2.Response(200, json=TOKEN_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.waitpoints.retrieve_token("wp_1234")
        assert isinstance(result, WaitpointTokenObject)
        assert result.id == "wp_1234"
