"""Tests for the AsyncClient class and AsyncBaseClient."""

from __future__ import annotations

import os
from typing import Any
from unittest.mock import patch

import httpx2
import pytest
import respx

from triggerdev import AsyncClient
from triggerdev._exceptions import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    ConflictError,
    ContentTooLargeError,
    HTTPNotImplementedError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ServiceUnavailableError,
    TriggerDevError,
    UnprocessableEntityError,
)


class TestAsyncClientConstructor:
    def test_api_key_from_param(self) -> None:
        client = AsyncClient(api_key="tr_dev_sk_test")
        assert client.api_key == "tr_dev_sk_test"

    def test_api_key_from_env(self) -> None:
        with patch.dict(os.environ, {"TRIGGER_SECRET_KEY": "tr_dev_sk_env"}):
            client = AsyncClient()
            assert client.api_key == "tr_dev_sk_env"

    def test_api_key_missing_raises(self) -> None:
        with patch.dict(os.environ, {}, clear=True), pytest.raises(TriggerDevError, match="API key"):
            AsyncClient()

    def test_param_overrides_env(self) -> None:
        with patch.dict(os.environ, {"TRIGGER_SECRET_KEY": "tr_dev_sk_env"}):
            client = AsyncClient(api_key="tr_dev_sk_param")
            assert client.api_key == "tr_dev_sk_param"

    def test_default_base_url(self) -> None:
        client = AsyncClient(api_key="tr_dev_sk_test")
        assert client.base_url == "https://api.trigger.dev"

    def test_custom_base_url(self) -> None:
        client = AsyncClient(api_key="tr_dev_sk_test", base_url="https://custom.example.com")
        assert client.base_url == "https://custom.example.com"

    def test_base_url_strips_trailing_slash(self) -> None:
        client = AsyncClient(api_key="tr_dev_sk_test", base_url="https://custom.example.com/")
        assert client.base_url == "https://custom.example.com"

    def test_base_url_from_trigger_api_url_env(self) -> None:
        with patch.dict(os.environ, {"TRIGGER_API_URL": "https://self-hosted.example.com"}, clear=False):
            client = AsyncClient(api_key="tr_dev_sk_test")
        assert client.base_url == "https://self-hosted.example.com"

    def test_trigger_api_url_takes_precedence_over_trigger_dev_base_url(self) -> None:
        with patch.dict(
            os.environ,
            {"TRIGGER_API_URL": "https://new.example.com", "TRIGGER_DEV_BASE_URL": "https://old.example.com"},
            clear=False,
        ):
            client = AsyncClient(api_key="tr_dev_sk_test")
        assert client.base_url == "https://new.example.com"

    def test_trigger_dev_base_url_still_works(self) -> None:
        with patch.dict(os.environ, {"TRIGGER_DEV_BASE_URL": "https://legacy.example.com"}, clear=False):
            client = AsyncClient(api_key="tr_dev_sk_test")
        assert client.base_url == "https://legacy.example.com"

    def test_base_url_param_overrides_env_vars(self) -> None:
        with patch.dict(os.environ, {"TRIGGER_API_URL": "https://env.example.com"}, clear=False):
            client = AsyncClient(api_key="tr_dev_sk_test", base_url="https://explicit.example.com")
        assert client.base_url == "https://explicit.example.com"

    def test_default_timeout(self) -> None:
        client = AsyncClient(api_key="tr_dev_sk_test")
        assert client.timeout == httpx2.Timeout(connect=5.0, read=60.0, write=10.0, pool=10.0)

    def test_follow_redirects_enabled(self) -> None:
        client = AsyncClient(api_key="tr_dev_sk_test")
        assert client._client.follow_redirects is True

    def test_custom_timeout_float(self) -> None:
        client = AsyncClient(api_key="tr_dev_sk_test", timeout=30.0)
        assert client.timeout == httpx2.Timeout(30.0)

    def test_custom_timeout_object(self) -> None:
        t = httpx2.Timeout(10.0, connect=5.0)
        client = AsyncClient(api_key="tr_dev_sk_test", timeout=t)
        assert client.timeout == t

    def test_resource_namespaces_exist(self) -> None:
        client = AsyncClient(api_key="tr_dev_sk_test")
        assert hasattr(client, "tasks")
        assert hasattr(client, "runs")
        assert hasattr(client, "schedules")


class TestAsyncClientContextManager:
    async def test_async_context_manager(self) -> None:
        async with AsyncClient(api_key="tr_dev_sk_test") as client:
            assert not client.is_closed
        assert client.is_closed

    async def test_aclose(self) -> None:
        client = AsyncClient(api_key="tr_dev_sk_test")
        assert not client.is_closed
        await client.aclose()
        assert client.is_closed

    async def test_custom_http_client_not_closed(self) -> None:
        http_client = httpx2.AsyncClient()
        client = AsyncClient(api_key="tr_dev_sk_test", http_client=http_client)
        await client.aclose()
        assert not http_client.is_closed
        await http_client.aclose()


class TestAsyncClientAuth:
    @respx.mock
    async def test_auth_header_sent(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/timezones").mock(
            return_value=httpx2.Response(200, json={"timezones": []})
        )
        async with AsyncClient(api_key="tr_dev_sk_test_1234") as client:
            await client.schedules.timezones()
        assert route.called
        request = route.calls[0].request
        assert request.headers["authorization"] == "Bearer tr_dev_sk_test_1234"


class TestAsyncErrorMapping:
    @pytest.mark.parametrize(
        ("status", "exc_cls"),
        [
            (400, BadRequestError),
            (401, AuthenticationError),
            (403, PermissionDeniedError),
            (404, NotFoundError),
            (409, ConflictError),
            (413, ContentTooLargeError),
            (422, UnprocessableEntityError),
            (429, RateLimitError),
            (500, InternalServerError),
            (501, HTTPNotImplementedError),
            (503, ServiceUnavailableError),
        ],
    )
    @respx.mock
    async def test_status_code_to_exception(self, status: int, exc_cls: type) -> None:
        respx.get("https://api.trigger.dev/api/v3/runs/run_1234").mock(
            return_value=httpx2.Response(status, json={"error": "test error"})
        )
        async with AsyncClient(api_key="tr_dev_sk_test_1234") as client:
            with pytest.raises(exc_cls):
                await client.runs.retrieve("run_1234")

    @respx.mock
    async def test_connection_error(self) -> None:
        respx.get("https://api.trigger.dev/api/v3/runs/run_1234").mock(
            side_effect=httpx2.ConnectError("Connection refused")
        )
        async with AsyncClient(api_key="tr_dev_sk_test_1234") as client:
            with pytest.raises(APIConnectionError):
                await client.runs.retrieve("run_1234")

    @respx.mock
    async def test_timeout_error(self) -> None:
        respx.get("https://api.trigger.dev/api/v3/runs/run_1234").mock(side_effect=httpx2.ReadTimeout("Read timed out"))
        async with AsyncClient(api_key="tr_dev_sk_test_1234") as client:
            with pytest.raises(APITimeoutError):
                await client.runs.retrieve("run_1234")


class TestAsyncPerRequestTimeout:
    async def test_timeout_float_forwarded_to_httpx(self) -> None:
        async with AsyncClient(api_key="sk_test") as client:
            captured_kwargs: dict[str, Any] = {}

            async def spy(*args: Any, **kwargs: Any) -> httpx2.Response:
                captured_kwargs.update(kwargs)
                return httpx2.Response(200, json={"timezones": []})

            client._client.request = spy  # type: ignore[assignment]
            await client.schedules.timezones(timeout=5.0)
            assert captured_kwargs["timeout"] == 5.0

    async def test_timeout_object_forwarded_to_httpx(self) -> None:
        t = httpx2.Timeout(10.0, connect=2.0)
        async with AsyncClient(api_key="sk_test") as client:
            captured_kwargs: dict[str, Any] = {}

            async def spy(*args: Any, **kwargs: Any) -> httpx2.Response:
                captured_kwargs.update(kwargs)
                return httpx2.Response(200, json={"timezones": []})

            client._client.request = spy  # type: ignore[assignment]
            await client.schedules.timezones(timeout=t)
            assert captured_kwargs["timeout"] is t

    async def test_no_timeout_omits_kwarg(self) -> None:
        async with AsyncClient(api_key="sk_test") as client:
            captured_kwargs: dict[str, Any] = {}

            async def spy(*args: Any, **kwargs: Any) -> httpx2.Response:
                captured_kwargs.update(kwargs)
                return httpx2.Response(200, json={"timezones": []})

            client._client.request = spy  # type: ignore[assignment]
            await client.schedules.timezones()
            assert "timeout" not in captured_kwargs


class TestAsyncPublicReExports:
    def test_async_client_importable_from_package(self) -> None:
        import triggerdev

        assert hasattr(triggerdev, "AsyncClient")
