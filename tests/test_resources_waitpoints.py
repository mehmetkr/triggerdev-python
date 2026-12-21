"""Tests for the Waitpoints resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import httpx2
import pytest
import respx

from triggerdev._pagination import SyncCursorPage
from triggerdev.types.waitpoints import (
    CompleteWaitpointTokenResponse,
    CreateWaitpointTokenRequest,
    CreateWaitpointTokenResponse,
    WaitpointTokenObject,
)

if TYPE_CHECKING:
    from triggerdev import Client

TOKEN_JSON = {
    "id": "wp_1234",
    "status": "WAITING",
    "idempotencyKey": "idem-1",
    "tags": ["tag1"],
    "url": "https://api.trigger.dev/waitpoints/wp_1234",
    "createdAt": "2024-01-01T00:00:00Z",
}

CREATE_TOKEN_JSON = {
    "id": "wp_1234",
    "isCached": False,
    "url": "https://api.trigger.dev/waitpoints/wp_1234",
}

COMPLETE_TOKEN_JSON = {
    "success": True,
}


class TestWaitpointsCreateToken:
    @respx.mock
    def test_create_token(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens").mock(
            return_value=httpx2.Response(200, json=CREATE_TOKEN_JSON)
        )
        result = client.waitpoints.create_token()
        assert isinstance(result, CreateWaitpointTokenResponse)
        assert route.called


class TestWaitpointsListTokens:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/waitpoints/tokens").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [TOKEN_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        result = client.waitpoints.list_tokens()
        assert isinstance(result, SyncCursorPage)
        assert route.called

    @respx.mock
    def test_list_with_filters(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/waitpoints/tokens").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        client.waitpoints.list_tokens(
            status=["WAITING"],
            tags=["tag1"],
            page_size=5,
        )
        url = str(route.calls[0].request.url)
        assert "filter%5Bstatus%5D" in url or "filter[status]" in url
        assert "filter%5Btags%5D" in url or "filter[tags]" in url
        assert "page%5Bsize%5D" in url or "page[size]" in url


class TestWaitpointsCompleteTokenCallback:
    @respx.mock
    def test_complete_callback(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens/wp_1234/callback/hash123").mock(
            return_value=httpx2.Response(200, json=COMPLETE_TOKEN_JSON)
        )
        result = client.waitpoints.complete_token_callback("wp_1234", "hash123")
        assert isinstance(result, CompleteWaitpointTokenResponse)
        assert route.called

    @respx.mock
    def test_complete_callback_no_auth_header(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens/wp_1234/callback/hash123").mock(
            return_value=httpx2.Response(200, json=COMPLETE_TOKEN_JSON)
        )
        client.waitpoints.complete_token_callback("wp_1234", "hash123")
        assert "authorization" not in {k.lower() for k in route.calls[0].request.headers}


class TestWaitpointsCompleteToken:
    @respx.mock
    def test_complete_token(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens/wp_1234/complete").mock(
            return_value=httpx2.Response(200, json=COMPLETE_TOKEN_JSON)
        )
        result = client.waitpoints.complete_token("wp_1234")
        assert isinstance(result, CompleteWaitpointTokenResponse)
        assert route.called


class TestWaitpointsCreateTokenFlatKwargs:
    @respx.mock
    def test_flat_kwargs_sends_correct_body(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens").mock(
            return_value=httpx2.Response(200, json=CREATE_TOKEN_JSON)
        )
        client.waitpoints.create_token(
            idempotency_key="key-1",
            idempotency_key_ttl="1h",
            token_timeout="30s",
            tags=["t1", "t2"],
        )
        body = json.loads(route.calls[0].request.content)
        assert body["idempotencyKey"] == "key-1"
        assert body["idempotencyKeyTTL"] == "1h"
        assert body["timeout"] == "30s"
        assert body["tags"] == ["t1", "t2"]

    @respx.mock
    def test_body_model_still_works(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens").mock(
            return_value=httpx2.Response(200, json=CREATE_TOKEN_JSON)
        )
        client.waitpoints.create_token(body=CreateWaitpointTokenRequest(idempotency_key="key-2"))
        body = json.loads(route.calls[0].request.content)
        assert body["idempotencyKey"] == "key-2"

    def test_body_and_kwargs_raises_value_error(self, client: Client) -> None:
        with pytest.raises(ValueError, match="Cannot pass both"):
            client.waitpoints.create_token(
                body=CreateWaitpointTokenRequest(idempotency_key="key"),
                idempotency_key="other-key",
            )


class TestWaitpointsCompleteTokenFlatKwargs:
    @respx.mock
    def test_flat_kwargs_sends_data(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/waitpoints/tokens/wp_1234/complete").mock(
            return_value=httpx2.Response(200, json=COMPLETE_TOKEN_JSON)
        )
        client.waitpoints.complete_token("wp_1234", data={"result": 42})
        body = json.loads(route.calls[0].request.content)
        assert body["data"] == {"result": 42}


class TestWaitpointsRetrieveToken:
    @respx.mock
    def test_retrieve_token(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/waitpoints/tokens/wp_1234").mock(
            return_value=httpx2.Response(200, json=TOKEN_JSON)
        )
        result = client.waitpoints.retrieve_token("wp_1234")
        assert isinstance(result, WaitpointTokenObject)
        assert result.id == "wp_1234"
