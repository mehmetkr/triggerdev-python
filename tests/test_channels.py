"""Tests for session channel client."""

from __future__ import annotations

from typing import Any

import httpx2
import pytest
import respx

from triggerdev._channels import AsyncChannelClient, ChannelClient
from triggerdev._exceptions import (
    BadRequestError,
    ConflictError,
    SessionClosedError,
    SessionExpiredError,
    StreamingError,
)
from triggerdev._retry import DEFAULT_MAX_STREAM_RECONNECTS

_SEND_SUCCESS: dict[str, object] = {"ok": True, "seq": 1}


class TestChannelClient:
    def _make_client(
        self,
        *,
        base_url: str = "https://api.trigger.dev",
        api_key: str = "tr_dev_sk_test_1234",
    ) -> ChannelClient:
        http_client = httpx2.Client()
        return ChannelClient(
            http_client=http_client,
            base_url=base_url,
            api_key=api_key,
        )

    def test_send_success(self) -> None:
        client = self._make_client()
        with respx.mock:
            respx.post("https://api.trigger.dev/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(200, json=_SEND_SUCCESS)
            )
            result = client.send("sess_123", {"message": "hello"})

        assert result["ok"] is True
        assert result["seq"] == 1

    def test_send_with_part_id(self) -> None:
        client = self._make_client()
        with respx.mock:
            route = respx.post("https://api.trigger.dev/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(200, json=_SEND_SUCCESS)
            )
            client.send("sess_123", {"message": "hello"}, part_id="part-abc")

        assert route.calls[0].request.headers["x-part-id"] == "part-abc"

    def test_send_session_closed_409(self) -> None:
        client = self._make_client()
        with respx.mock:
            respx.post("https://api.trigger.dev/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(409, json={"error": "session_closed"})
            )
            with pytest.raises(SessionClosedError):
                client.send("sess_123", {"message": "hello"})

    def test_send_session_expired_400(self) -> None:
        client = self._make_client()
        with respx.mock:
            respx.post("https://api.trigger.dev/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(400, json={"error": "session_expired"})
            )
            with pytest.raises(SessionExpiredError):
                client.send("sess_123", {"message": "hello"})

    def test_send_auth_header(self) -> None:
        client = self._make_client(api_key="tr_dev_sk_secret")
        with respx.mock:
            route = respx.post("https://api.trigger.dev/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(200, json=_SEND_SUCCESS)
            )
            client.send("sess_123", {"message": "hello"})

        assert route.calls[0].request.headers["authorization"] == "Bearer tr_dev_sk_secret"

    def test_send_custom_base_url(self) -> None:
        client = self._make_client(base_url="https://custom.example.com")
        with respx.mock:
            respx.post("https://custom.example.com/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(200, json=_SEND_SUCCESS)
            )
            result = client.send("sess_123", {"message": "hello"})

        assert result["ok"] is True

    def test_read_returns_stream(self) -> None:
        client = self._make_client()
        sse_body = 'event: batch\ndata: {"n": 1}\nid: 1\n\n'
        with respx.mock:
            respx.get("https://api.trigger.dev/realtime/v1/sessions/sess_123/out").mock(
                return_value=httpx2.Response(
                    200,
                    content=sse_body.encode(),
                    headers={"content-type": "text/event-stream"},
                )
            )
            with client.read("sess_123") as stream:
                events = list(stream)

        assert len(events) == 1
        assert events[0].event == "batch"

    def test_read_session_closed_409(self) -> None:
        client = self._make_client()
        with respx.mock:
            respx.get("https://api.trigger.dev/realtime/v1/sessions/sess_123/out").mock(
                return_value=httpx2.Response(409, json={"error": "session_closed"})
            )
            with pytest.raises(SessionClosedError), client.read("sess_123") as stream:
                list(stream)

    def test_read_with_last_event_id(self) -> None:
        client = self._make_client()
        sse_body = "data: hello\nid: 50\n\n"
        with respx.mock:
            route = respx.get("https://api.trigger.dev/realtime/v1/sessions/sess_123/out").mock(
                return_value=httpx2.Response(
                    200,
                    content=sse_body.encode(),
                    headers={"content-type": "text/event-stream"},
                )
            )
            with client.read("sess_123", last_event_id="42") as stream:
                list(stream)

        assert route.calls[0].request.headers["last-event-id"] == "42"

    def test_drain_success(self) -> None:
        client = self._make_client()
        records = [{"seq": 1, "data": "first"}, {"seq": 2, "data": "second"}]
        with respx.mock:
            respx.get("https://api.trigger.dev/realtime/v1/sessions/sess_123/out/records").mock(
                return_value=httpx2.Response(200, json=records)
            )
            result = client.drain("sess_123")

        assert len(result) == 2

    def test_drain_with_after_event_id(self) -> None:
        client = self._make_client()
        with respx.mock:
            route = respx.get("https://api.trigger.dev/realtime/v1/sessions/sess_123/out/records").mock(
                return_value=httpx2.Response(200, json=[])
            )
            client.drain("sess_123", after_event_id="10")

        assert route.calls[0].request.url.params["afterEventId"] == "10"

    def test_send_other_error_raises_httpx(self) -> None:
        client = self._make_client()
        with respx.mock:
            respx.post("https://api.trigger.dev/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(500)
            )
            with pytest.raises(httpx2.HTTPStatusError):
                client.send("sess_123", {"message": "hello"})

    def test_default_max_reconnects(self) -> None:
        assert DEFAULT_MAX_STREAM_RECONNECTS == 5


class TestAsyncChannelClient:
    def _make_client(
        self,
        *,
        base_url: str = "https://api.trigger.dev",
        api_key: str = "tr_dev_sk_test_1234",
    ) -> AsyncChannelClient:
        http_client = httpx2.AsyncClient()
        return AsyncChannelClient(
            http_client=http_client,
            base_url=base_url,
            api_key=api_key,
        )

    @pytest.mark.asyncio
    async def test_send_success(self) -> None:
        client = self._make_client()
        with respx.mock:
            respx.post("https://api.trigger.dev/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(200, json=_SEND_SUCCESS)
            )
            result = await client.send("sess_123", {"message": "hello"})

        assert result["ok"] is True

    @pytest.mark.asyncio
    async def test_send_session_closed_409(self) -> None:
        client = self._make_client()
        with respx.mock:
            respx.post("https://api.trigger.dev/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(409, json={"error": "session_closed"})
            )
            with pytest.raises(SessionClosedError):
                await client.send("sess_123", {"message": "hello"})

    @pytest.mark.asyncio
    async def test_send_session_expired_400(self) -> None:
        client = self._make_client()
        with respx.mock:
            respx.post("https://api.trigger.dev/realtime/v1/sessions/sess_123/in/append").mock(
                return_value=httpx2.Response(400, json={"error": "session_expired"})
            )
            with pytest.raises(SessionExpiredError):
                await client.send("sess_123", {"message": "hello"})

    @pytest.mark.asyncio
    async def test_read_returns_stream(self) -> None:
        client = self._make_client()
        sse_body = 'event: batch\ndata: {"n": 1}\nid: 1\n\n'
        with respx.mock:
            respx.get("https://api.trigger.dev/realtime/v1/sessions/sess_123/out").mock(
                return_value=httpx2.Response(
                    200,
                    content=sse_body.encode(),
                    headers={"content-type": "text/event-stream"},
                )
            )
            stream = await client.read("sess_123")
            async with stream:
                events = [event async for event in stream]

        assert len(events) == 1
        assert events[0].event == "batch"

    @pytest.mark.asyncio
    async def test_read_session_closed_409(self) -> None:
        client = self._make_client()
        with respx.mock:
            respx.get("https://api.trigger.dev/realtime/v1/sessions/sess_123/out").mock(
                return_value=httpx2.Response(409, json={"error": "session_closed"})
            )
            with pytest.raises(SessionClosedError):
                await client.read("sess_123")

    @pytest.mark.asyncio
    async def test_drain_success(self) -> None:
        client = self._make_client()
        records = [{"seq": 1, "data": "first"}]
        with respx.mock:
            respx.get("https://api.trigger.dev/realtime/v1/sessions/sess_123/out/records").mock(
                return_value=httpx2.Response(200, json=records)
            )
            result = await client.drain("sess_123")

        assert len(result) == 1


_SSE_URL = "https://api.trigger.dev/realtime/v1/sessions/sess_123/out"


def _sse_response(body: str, status: int = 200) -> httpx2.Response:
    return httpx2.Response(
        status,
        content=body.encode(),
        headers={"content-type": "text/event-stream"},
    )


class TestReconnectingStreamSync:
    def _make_client(self) -> ChannelClient:
        http_client = httpx2.Client()
        return ChannelClient(
            http_client=http_client,
            base_url="https://api.trigger.dev",
            api_key="tr_dev_sk_test",
        )

    def test_reconnects_after_transport_error(self) -> None:
        client = self._make_client()
        call_count = 0

        def handler(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise httpx2.ConnectError("connection refused")
            return _sse_response("data: hello\nid: 1\n\n")

        with respx.mock:
            respx.get(_SSE_URL).mock(side_effect=handler)
            with client.read_with_reconnect("sess_123") as stream:
                events = list(stream)

        assert len(events) == 1
        assert events[0].data == "hello"
        assert call_count == 2

    def test_last_event_id_passed_on_reconnect(self) -> None:
        client = self._make_client()
        call_count = 0
        captured_headers: list[dict[str, str]] = []

        def handler(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            captured_headers.append(dict(request.headers))
            if call_count == 1:
                return _sse_response("data: first\nid: 42\n\ndata: second\nid: 43\n\n")
            return _sse_response("data: third\nid: 44\n\n")

        with respx.mock:
            respx.get(_SSE_URL).mock(side_effect=handler)
            with client.read_with_reconnect("sess_123") as stream:
                events = []
                for event in stream:
                    events.append(event)
                    if len(events) == 2:
                        break

        assert events[0].id == "42"
        assert events[1].id == "43"

    def test_max_reconnects_raises_streaming_error(self) -> None:
        client = self._make_client()

        def handler(request: httpx2.Request) -> httpx2.Response:
            raise httpx2.ConnectError("connection refused")

        with respx.mock:
            respx.get(_SSE_URL).mock(side_effect=handler)
            with (
                pytest.raises(StreamingError, match="reconnect"),
                client.read_with_reconnect("sess_123", max_reconnects=2) as stream,
            ):
                list(stream)

    def test_terminal_session_closed_not_retried(self) -> None:
        client = self._make_client()
        call_count = 0

        def handler(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            return httpx2.Response(409, json={"error": "session_closed"})

        with respx.mock:
            respx.get(_SSE_URL).mock(side_effect=handler)
            with pytest.raises(SessionClosedError), client.read_with_reconnect("sess_123") as stream:
                list(stream)

        assert call_count == 1

    def test_terminal_session_expired_not_retried(self) -> None:
        client = self._make_client()
        call_count = 0

        def handler(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            return httpx2.Response(400, json={"error": "session_expired"})

        with respx.mock:
            respx.get(_SSE_URL).mock(side_effect=handler)
            with pytest.raises(SessionExpiredError), client.read_with_reconnect("sess_123") as stream:
                list(stream)

        assert call_count == 1

    def test_retries_on_server_error(self) -> None:
        client = self._make_client()
        call_count = 0

        def handler(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return httpx2.Response(503)
            return _sse_response("data: recovered\nid: 1\n\n")

        with respx.mock:
            respx.get(_SSE_URL).mock(side_effect=handler)
            with client.read_with_reconnect("sess_123") as stream:
                events = list(stream)

        assert len(events) == 1
        assert events[0].data == "recovered"
        assert call_count == 2


class TestReconnectingStreamAsync:
    def _make_client(self) -> AsyncChannelClient:
        http_client = httpx2.AsyncClient()
        return AsyncChannelClient(
            http_client=http_client,
            base_url="https://api.trigger.dev",
            api_key="tr_dev_sk_test",
        )

    @pytest.mark.asyncio
    async def test_reconnects_after_transport_error(self) -> None:
        client = self._make_client()
        call_count = 0

        def handler(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise httpx2.ConnectError("connection refused")
            return _sse_response("data: hello\nid: 1\n\n")

        with respx.mock:
            respx.get(_SSE_URL).mock(side_effect=handler)
            async with client.read_with_reconnect("sess_123") as stream:
                events = [event async for event in stream]

        assert len(events) == 1
        assert call_count == 2

    @pytest.mark.asyncio
    async def test_max_reconnects_raises_streaming_error(self) -> None:
        client = self._make_client()

        def handler(request: httpx2.Request) -> httpx2.Response:
            raise httpx2.ConnectError("connection refused")

        with respx.mock:
            respx.get(_SSE_URL).mock(side_effect=handler)
            with pytest.raises(StreamingError, match="reconnect"):
                await self._consume(client, "sess_123", max_reconnects=2)

    @pytest.mark.asyncio
    async def test_terminal_session_closed_not_retried(self) -> None:
        client = self._make_client()
        call_count = 0

        def handler(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            return httpx2.Response(409, json={"error": "session_closed"})

        with respx.mock:
            respx.get(_SSE_URL).mock(side_effect=handler)
            with pytest.raises(SessionClosedError):
                await self._consume(client, "sess_123")

        assert call_count == 1

    @staticmethod
    async def _consume(
        client: AsyncChannelClient,
        session: str,
        **kwargs: Any,
    ) -> None:
        async with client.read_with_reconnect(session, **kwargs) as stream:
            async for _ in stream:
                pass


class TestExceptionHierarchy:
    def test_streaming_error_is_triggerdev_error(self) -> None:
        from triggerdev._exceptions import TriggerDevError

        err = StreamingError("parse error")
        assert isinstance(err, TriggerDevError)

    def test_session_closed_is_conflict(self) -> None:
        response = httpx2.Response(409, request=httpx2.Request("POST", "https://example.com"))
        err = SessionClosedError("closed", response=response, body=None)
        assert isinstance(err, ConflictError)
        assert err.status_code == 409

    def test_session_expired_is_bad_request(self) -> None:
        response = httpx2.Response(400, request=httpx2.Request("POST", "https://example.com"))
        err = SessionExpiredError("expired", response=response, body=None)
        assert isinstance(err, BadRequestError)
        assert err.status_code == 400
