"""Tests for retry with exponential backoff."""

from __future__ import annotations

from unittest.mock import patch

import httpx2
import pytest
import respx

from triggerdev import AsyncClient, Client
from triggerdev._exceptions import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    InternalServerError,
    RateLimitError,
    ServiceUnavailableError,
)
from triggerdev._retry import (
    INITIAL_RETRY_DELAY,
    MAX_RETRY_AFTER,
    MAX_RETRY_DELAY,
    calculate_retry_delay,
    is_retryable_method,
    is_retryable_request,
    should_retry_status,
)

_SUCCESS_RUN_JSON: dict[str, object] = {
    "id": "run_1",
    "status": "COMPLETED",
    "taskIdentifier": "my-task",
    "isTest": False,
    "attempts": [],
    "createdAt": "2026-01-01T00:00:00Z",
    "updatedAt": "2026-01-01T00:00:00Z",
}


class TestIsRetryableMethod:
    def test_get_is_retryable(self) -> None:
        assert is_retryable_method("GET") is True

    def test_put_is_retryable(self) -> None:
        assert is_retryable_method("PUT") is True

    def test_delete_is_retryable(self) -> None:
        assert is_retryable_method("DELETE") is True

    def test_head_is_retryable(self) -> None:
        assert is_retryable_method("HEAD") is True

    def test_options_is_retryable(self) -> None:
        assert is_retryable_method("OPTIONS") is True

    def test_post_not_retryable(self) -> None:
        assert is_retryable_method("POST") is False

    def test_patch_not_retryable(self) -> None:
        assert is_retryable_method("PATCH") is False

    def test_case_insensitive(self) -> None:
        assert is_retryable_method("get") is True
        assert is_retryable_method("post") is False


class TestIsRetryableRequest:
    def test_429_retryable_for_post(self) -> None:
        assert is_retryable_request("POST", 429) is True

    def test_429_retryable_for_patch(self) -> None:
        assert is_retryable_request("PATCH", 429) is True

    def test_429_retryable_for_get(self) -> None:
        assert is_retryable_request("GET", 429) is True

    def test_500_not_retryable_for_post(self) -> None:
        assert is_retryable_request("POST", 500) is False

    def test_500_retryable_for_get(self) -> None:
        assert is_retryable_request("GET", 500) is True

    def test_408_not_retryable_for_patch(self) -> None:
        assert is_retryable_request("PATCH", 408) is False

    def test_408_retryable_for_put(self) -> None:
        assert is_retryable_request("PUT", 408) is True

    def test_case_insensitive(self) -> None:
        assert is_retryable_request("post", 429) is True
        assert is_retryable_request("post", 500) is False


class TestShouldRetryStatus:
    def test_retryable_status_codes(self) -> None:
        for code in (408, 429, 500, 502, 503, 504):
            assert should_retry_status(code) is True, f"{code} should be retryable"

    def test_non_retryable_status_codes(self) -> None:
        for code in (400, 401, 403, 404, 409, 413, 422):
            assert should_retry_status(code) is False, f"{code} should not be retryable"

    def test_all_5xx_retryable(self) -> None:
        for code in (500, 501, 502, 503, 504, 505, 511, 599):
            assert should_retry_status(code) is True, f"{code} should be retryable"

    def test_2xx_not_retryable(self) -> None:
        assert should_retry_status(200) is False
        assert should_retry_status(204) is False


class TestCalculateRetryDelay:
    @patch("triggerdev._retry.random")
    def test_first_attempt_base_delay(self, mock_random: object) -> None:
        from unittest.mock import MagicMock

        mock = MagicMock()
        mock.random.return_value = 0.0
        with patch("triggerdev._retry.random", mock):
            delay = calculate_retry_delay(0)
        assert delay == pytest.approx(INITIAL_RETRY_DELAY * 1.0)

    @patch("triggerdev._retry.random")
    def test_exponential_growth(self, mock_random: object) -> None:
        from unittest.mock import MagicMock

        mock = MagicMock()
        mock.random.return_value = 0.0
        with patch("triggerdev._retry.random", mock):
            d0 = calculate_retry_delay(0)
            d1 = calculate_retry_delay(1)
            d2 = calculate_retry_delay(2)
        assert d1 == pytest.approx(d0 * 2)
        assert d2 == pytest.approx(d1 * 2)

    @patch("triggerdev._retry.random")
    def test_caps_at_max_delay(self, mock_random: object) -> None:
        from unittest.mock import MagicMock

        mock = MagicMock()
        mock.random.return_value = 0.0
        with patch("triggerdev._retry.random", mock):
            delay = calculate_retry_delay(10)
        assert delay == pytest.approx(MAX_RETRY_DELAY)

    @patch("triggerdev._retry.random")
    def test_jitter_reduces_delay(self, mock_random: object) -> None:
        from unittest.mock import MagicMock

        mock = MagicMock()
        mock.random.return_value = 1.0
        with patch("triggerdev._retry.random", mock):
            delay = calculate_retry_delay(0)
        assert delay == pytest.approx(INITIAL_RETRY_DELAY * 0.75)

    @patch("triggerdev._retry.random")
    def test_retry_after_overrides_backoff(self, mock_random: object) -> None:
        from unittest.mock import MagicMock

        mock = MagicMock()
        mock.random.return_value = 0.0
        with patch("triggerdev._retry.random", mock):
            delay = calculate_retry_delay(0, retry_after=5.0)
        assert delay == 5.0

    @patch("triggerdev._retry.random")
    def test_retry_after_capped(self, mock_random: object) -> None:
        from unittest.mock import MagicMock

        mock = MagicMock()
        mock.random.return_value = 0.0
        with patch("triggerdev._retry.random", mock):
            delay = calculate_retry_delay(0, retry_after=MAX_RETRY_AFTER + 100)
        assert delay is None

    @patch("triggerdev._retry.random")
    def test_retry_after_zero_uses_backoff(self, mock_random: object) -> None:
        from unittest.mock import MagicMock

        mock = MagicMock()
        mock.random.return_value = 0.0
        with patch("triggerdev._retry.random", mock):
            delay = calculate_retry_delay(0, retry_after=0.0)
        assert delay == pytest.approx(INITIAL_RETRY_DELAY)

    @patch("triggerdev._retry.random")
    def test_retry_after_negative_uses_backoff(self, mock_random: object) -> None:
        from unittest.mock import MagicMock

        mock = MagicMock()
        mock.random.return_value = 0.0
        with patch("triggerdev._retry.random", mock):
            delay = calculate_retry_delay(0, retry_after=-1.0)
        assert delay == pytest.approx(INITIAL_RETRY_DELAY)


class TestRetryAfterOnBaseClass:
    def test_retry_after_on_api_status_error(self) -> None:
        resp = httpx2.Response(
            503,
            request=httpx2.Request("GET", "https://api.trigger.dev/test"),
            headers={"retry-after": "30"},
        )
        err = ServiceUnavailableError("unavailable", response=resp, body=None)
        assert err.retry_after == 30.0

    def test_retry_after_on_rate_limit_error(self) -> None:
        resp = httpx2.Response(
            429,
            request=httpx2.Request("GET", "https://api.trigger.dev/test"),
            headers={"retry-after": "5"},
        )
        err = RateLimitError("rate limited", response=resp, body=None)
        assert err.retry_after == 5.0

    def test_retry_after_absent(self) -> None:
        resp = httpx2.Response(
            500,
            request=httpx2.Request("GET", "https://api.trigger.dev/test"),
        )
        err = InternalServerError("error", response=resp, body=None)
        assert err.retry_after is None

    def test_retry_after_ms_preferred(self) -> None:
        resp = httpx2.Response(
            429,
            request=httpx2.Request("GET", "https://api.trigger.dev/test"),
            headers={"retry-after-ms": "1500", "retry-after": "10"},
        )
        err = RateLimitError("rate limited", response=resp, body=None)
        assert err.retry_after == 1.5

    def test_retry_after_ms_zero(self) -> None:
        resp = httpx2.Response(
            429,
            request=httpx2.Request("GET", "https://api.trigger.dev/test"),
            headers={"retry-after-ms": "0"},
        )
        err = RateLimitError("rate limited", response=resp, body=None)
        assert err.retry_after == 0.0

    def test_retry_after_non_numeric_ignored(self) -> None:
        resp = httpx2.Response(
            503,
            request=httpx2.Request("GET", "https://api.trigger.dev/test"),
            headers={"retry-after": "Wed, 21 Oct 2015 07:28:00 GMT"},
        )
        err = ServiceUnavailableError("unavailable", response=resp, body=None)
        assert err.retry_after is None


class TestSyncRetry:
    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_retries_on_500(self, mock_time: object) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            side_effect=[
                httpx2.Response(500, json={"error": "internal"}),
                httpx2.Response(500, json={"error": "internal"}),
                httpx2.Response(200, json=_SUCCESS_RUN_JSON),
            ]
        )
        with Client(api_key="sk_test") as client:
            result = client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 3

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_retries_on_429(self, mock_time: object) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            side_effect=[
                httpx2.Response(429, json={"error": "rate limited"}),
                httpx2.Response(200, json=_SUCCESS_RUN_JSON),
            ]
        )
        with Client(api_key="sk_test") as client:
            result = client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_retries_on_connection_error(self, mock_time: object) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            side_effect=[
                httpx2.ConnectError("refused"),
                httpx2.Response(200, json=_SUCCESS_RUN_JSON),
            ]
        )
        with Client(api_key="sk_test") as client:
            result = client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_retries_on_timeout(self, mock_time: object) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            side_effect=[
                httpx2.ReadTimeout("timed out"),
                httpx2.Response(200, json=_SUCCESS_RUN_JSON),
            ]
        )
        with Client(api_key="sk_test") as client:
            result = client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2

    @respx.mock
    def test_no_retry_on_400(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            return_value=httpx2.Response(400, json={"error": "bad request"})
        )
        with Client(api_key="sk_test") as client, pytest.raises(APIStatusError):
            client.runs.retrieve("run_1")
        assert route.call_count == 1

    @respx.mock
    def test_no_retry_on_401(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            return_value=httpx2.Response(401, json={"error": "unauthorized"})
        )
        with Client(api_key="sk_test") as client, pytest.raises(APIStatusError):
            client.runs.retrieve("run_1")
        assert route.call_count == 1

    @respx.mock
    def test_no_retry_on_404(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            return_value=httpx2.Response(404, json={"error": "not found"})
        )
        with Client(api_key="sk_test") as client, pytest.raises(APIStatusError):
            client.runs.retrieve("run_1")
        assert route.call_count == 1

    @respx.mock
    def test_no_retry_on_409(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            return_value=httpx2.Response(409, json={"error": "conflict"})
        )
        with Client(api_key="sk_test") as client, pytest.raises(APIStatusError):
            client.runs.retrieve("run_1")
        assert route.call_count == 1

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_exhausts_retries_then_raises(self, mock_time: object) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            return_value=httpx2.Response(500, json={"error": "internal"})
        )
        with Client(api_key="sk_test") as client, pytest.raises(InternalServerError):
            client.runs.retrieve("run_1")
        assert route.call_count == 3

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_exhausts_retries_connection_error(self, mock_time: object) -> None:
        respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(side_effect=httpx2.ConnectError("refused"))
        with Client(api_key="sk_test") as client, pytest.raises(APIConnectionError):
            client.runs.retrieve("run_1")

    @respx.mock
    def test_max_retries_zero_no_retry(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            return_value=httpx2.Response(500, json={"error": "internal"})
        )
        with Client(api_key="sk_test", max_retries=0) as client, pytest.raises(InternalServerError):
            client.runs.retrieve("run_1")
        assert route.call_count == 1

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_respects_retry_after_header(self, mock_time: object) -> None:
        from unittest.mock import MagicMock

        mock_time_obj = MagicMock()
        with patch("triggerdev._base_client.time", mock_time_obj):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                side_effect=[
                    httpx2.Response(429, json={"error": "rate limited"}, headers={"retry-after": "3"}),
                    httpx2.Response(200, json=_SUCCESS_RUN_JSON),
                ]
            )
            with Client(api_key="sk_test") as client:
                client.runs.retrieve("run_1")
        assert route.call_count == 2
        mock_time_obj.sleep.assert_called_once()
        sleep_arg = mock_time_obj.sleep.call_args[0][0]
        assert sleep_arg == pytest.approx(3.0)

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_retry_after_exceeds_cap_raises_immediately(self, mock_time: object) -> None:
        from unittest.mock import MagicMock

        mock_time_obj = MagicMock()
        with patch("triggerdev._base_client.time", mock_time_obj):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                return_value=httpx2.Response(429, json={"error": "rate limited"}, headers={"retry-after": "3600"})
            )
            with Client(api_key="sk_test") as client, pytest.raises(RateLimitError):
                client.runs.retrieve("run_1")
        assert route.call_count == 1
        mock_time_obj.sleep.assert_not_called()


_CANCEL_RUN_JSON: dict[str, object] = {"id": "run_1"}

_UPDATE_METADATA_JSON: dict[str, object] = {"metadata": {"key": "value"}}


class TestSyncMethodAwareRetry:
    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_post_not_retried_on_500(self, mock_time: object) -> None:
        route = respx.post("https://api.trigger.dev/api/v2/runs/run_1/cancel").mock(
            return_value=httpx2.Response(500, json={"error": "internal"})
        )
        with Client(api_key="sk_test") as client, pytest.raises(InternalServerError):
            client.runs.cancel("run_1")
        assert route.call_count == 1

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_put_retried_on_500(self, mock_time: object) -> None:
        route = respx.put(url__startswith="https://api.trigger.dev/api/v1/runs/run_1/metadata").mock(
            side_effect=[
                httpx2.Response(500, json={"error": "internal"}),
                httpx2.Response(200, json=_UPDATE_METADATA_JSON),
            ]
        )
        with Client(api_key="sk_test") as client:
            client.runs.update_metadata("run_1", metadata={"key": "value"})
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_get_retried_on_500(self, mock_time: object) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            side_effect=[
                httpx2.Response(500, json={"error": "internal"}),
                httpx2.Response(200, json=_SUCCESS_RUN_JSON),
            ]
        )
        with Client(api_key="sk_test") as client:
            result = client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2

    @respx.mock
    def test_post_not_retried_on_timeout(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v2/runs/run_1/cancel").mock(
            side_effect=httpx2.ReadTimeout("timed out")
        )
        with Client(api_key="sk_test") as client, pytest.raises(APITimeoutError):
            client.runs.cancel("run_1")
        assert route.call_count == 1

    @respx.mock
    def test_post_not_retried_on_connection_error(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v2/runs/run_1/cancel").mock(
            side_effect=httpx2.ConnectError("refused")
        )
        with Client(api_key="sk_test") as client, pytest.raises(APIConnectionError):
            client.runs.cancel("run_1")
        assert route.call_count == 1

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_delete_retried_on_429(self, mock_time: object) -> None:
        route = respx.delete(url__startswith="https://api.trigger.dev/api/v1/schedules/").mock(
            side_effect=[
                httpx2.Response(429, json={"error": "rate limited"}),
                httpx2.Response(200),
            ]
        )
        with Client(api_key="sk_test") as client:
            client.schedules.delete("sched_1")
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_post_retried_on_429(self, mock_time: object) -> None:
        route = respx.post("https://api.trigger.dev/api/v2/runs/run_1/cancel").mock(
            side_effect=[
                httpx2.Response(429, json={"error": "rate limited"}),
                httpx2.Response(200, json={"id": "run_1"}),
            ]
        )
        with Client(api_key="sk_test") as client:
            result = client.runs.cancel("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.time")
    def test_get_retried_on_timeout(self, mock_time: object) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            side_effect=[
                httpx2.ReadTimeout("timed out"),
                httpx2.Response(200, json=_SUCCESS_RUN_JSON),
            ]
        )
        with Client(api_key="sk_test") as client:
            result = client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2


class TestAsyncRetry:
    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_retries_on_500(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                side_effect=[
                    httpx2.Response(500, json={"error": "internal"}),
                    httpx2.Response(500, json={"error": "internal"}),
                    httpx2.Response(200, json=_SUCCESS_RUN_JSON),
                ]
            )
            async with AsyncClient(api_key="sk_test") as client:
                result = await client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 3

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_retries_on_connection_error(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                side_effect=[
                    httpx2.ConnectError("refused"),
                    httpx2.Response(200, json=_SUCCESS_RUN_JSON),
                ]
            )
            async with AsyncClient(api_key="sk_test") as client:
                result = await client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_exhausts_retries_then_raises(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                return_value=httpx2.Response(500, json={"error": "internal"})
            )
            async with AsyncClient(api_key="sk_test") as client:
                with pytest.raises(InternalServerError):
                    await client.runs.retrieve("run_1")
        assert route.call_count == 3

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_retries_on_timeout(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                side_effect=[
                    httpx2.ReadTimeout("timed out"),
                    httpx2.Response(200, json=_SUCCESS_RUN_JSON),
                ]
            )
            async with AsyncClient(api_key="sk_test") as client:
                result = await client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_respects_retry_after_header(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                side_effect=[
                    httpx2.Response(429, json={"error": "rate limited"}, headers={"retry-after": "3"}),
                    httpx2.Response(200, json=_SUCCESS_RUN_JSON),
                ]
            )
            async with AsyncClient(api_key="sk_test") as client:
                await client.runs.retrieve("run_1")
        assert route.call_count == 2
        mock_aio.sleep.assert_called_once()
        sleep_arg = mock_aio.sleep.call_args[0][0]
        assert sleep_arg == pytest.approx(3.0)

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_retry_after_exceeds_cap_raises_immediately(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                return_value=httpx2.Response(429, json={"error": "rate limited"}, headers={"retry-after": "3600"})
            )
            async with AsyncClient(api_key="sk_test") as client:
                with pytest.raises(RateLimitError):
                    await client.runs.retrieve("run_1")
        assert route.call_count == 1
        mock_aio.sleep.assert_not_called()

    @respx.mock
    async def test_max_retries_zero_no_retry(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
            return_value=httpx2.Response(500, json={"error": "internal"})
        )
        async with AsyncClient(api_key="sk_test", max_retries=0) as client:
            with pytest.raises(InternalServerError):
                await client.runs.retrieve("run_1")
        assert route.call_count == 1


class TestAsyncMethodAwareRetry:
    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_post_not_retried_on_500(self, mock_asyncio: object) -> None:
        route = respx.post("https://api.trigger.dev/api/v2/runs/run_1/cancel").mock(
            return_value=httpx2.Response(500, json={"error": "internal"})
        )
        async with AsyncClient(api_key="sk_test") as client:
            with pytest.raises(InternalServerError):
                await client.runs.cancel("run_1")
        assert route.call_count == 1

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_put_retried_on_500(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.put(url__startswith="https://api.trigger.dev/api/v1/runs/run_1/metadata").mock(
                side_effect=[
                    httpx2.Response(500, json={"error": "internal"}),
                    httpx2.Response(200, json=_UPDATE_METADATA_JSON),
                ]
            )
            async with AsyncClient(api_key="sk_test") as client:
                await client.runs.update_metadata("run_1", metadata={"key": "value"})
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_get_retried_on_500(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                side_effect=[
                    httpx2.Response(500, json={"error": "internal"}),
                    httpx2.Response(200, json=_SUCCESS_RUN_JSON),
                ]
            )
            async with AsyncClient(api_key="sk_test") as client:
                result = await client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2

    @respx.mock
    async def test_post_not_retried_on_timeout(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v2/runs/run_1/cancel").mock(
            side_effect=httpx2.ReadTimeout("timed out")
        )
        async with AsyncClient(api_key="sk_test") as client:
            with pytest.raises(APITimeoutError):
                await client.runs.cancel("run_1")
        assert route.call_count == 1

    @respx.mock
    async def test_post_not_retried_on_connection_error(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v2/runs/run_1/cancel").mock(
            side_effect=httpx2.ConnectError("refused")
        )
        async with AsyncClient(api_key="sk_test") as client:
            with pytest.raises(APIConnectionError):
                await client.runs.cancel("run_1")
        assert route.call_count == 1

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_delete_retried_on_429(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.delete(url__startswith="https://api.trigger.dev/api/v1/schedules/").mock(
                side_effect=[
                    httpx2.Response(429, json={"error": "rate limited"}),
                    httpx2.Response(200),
                ]
            )
            async with AsyncClient(api_key="sk_test") as client:
                await client.schedules.delete("sched_1")
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_post_retried_on_429(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.post("https://api.trigger.dev/api/v2/runs/run_1/cancel").mock(
                side_effect=[
                    httpx2.Response(429, json={"error": "rate limited"}),
                    httpx2.Response(200, json={"id": "run_1"}),
                ]
            )
            async with AsyncClient(api_key="sk_test") as client:
                result = await client.runs.cancel("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2

    @respx.mock
    @patch("triggerdev._base_client.asyncio")
    async def test_get_retried_on_timeout(self, mock_asyncio: object) -> None:
        from unittest.mock import AsyncMock, MagicMock

        mock_aio = MagicMock()
        mock_aio.sleep = AsyncMock()
        with patch("triggerdev._base_client.asyncio", mock_aio):
            route = respx.get("https://api.trigger.dev/api/v3/runs/run_1").mock(
                side_effect=[
                    httpx2.ReadTimeout("timed out"),
                    httpx2.Response(200, json=_SUCCESS_RUN_JSON),
                ]
            )
            async with AsyncClient(api_key="sk_test") as client:
                result = await client.runs.retrieve("run_1")
        assert result.id == "run_1"
        assert route.call_count == 2
