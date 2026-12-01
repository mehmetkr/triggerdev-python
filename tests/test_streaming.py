"""Tests for SSE parser and stream wrappers."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import AsyncMock, MagicMock

import pytest

from triggerdev._streaming import (
    AsyncStream,
    ServerSentEvent,
    SSEDecoder,
    Stream,
)

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Iterator


class TestServerSentEvent:
    def test_fields(self) -> None:
        event = ServerSentEvent(event="batch", data='{"key": 1}', id="42", retry=None)
        assert event.event == "batch"
        assert event.data == '{"key": 1}'
        assert event.id == "42"
        assert event.retry is None

    def test_frozen(self) -> None:
        event = ServerSentEvent(event="", data="x", id="", retry=None)
        with pytest.raises(AttributeError):
            event.data = "y"  # type: ignore[misc]

    def test_json(self) -> None:
        event = ServerSentEvent(event="batch", data='{"ok": true, "seq": 5}', id="1", retry=None)
        assert event.json() == {"ok": True, "seq": 5}

    def test_json_invalid(self) -> None:
        event = ServerSentEvent(event="ping", data="not json", id="", retry=None)
        with pytest.raises(ValueError, match="JSON"):
            event.json()

    def test_defaults(self) -> None:
        event = ServerSentEvent()
        assert event.event == ""
        assert event.data == ""
        assert event.id == ""
        assert event.retry is None


class TestSSEDecoder:
    def test_simple_event(self) -> None:
        decoder = SSEDecoder()
        lines = ["event: batch", 'data: {"key": 1}', "id: 42", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].event == "batch"
        assert events[0].data == '{"key": 1}'
        assert events[0].id == "42"

    def test_data_only(self) -> None:
        decoder = SSEDecoder()
        lines = ["data: hello", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].event == ""
        assert events[0].data == "hello"

    def test_multi_line_data(self) -> None:
        decoder = SSEDecoder()
        lines = ["data: line1", "data: line2", "data: line3", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].data == "line1\nline2\nline3"

    def test_comments_ignored(self) -> None:
        decoder = SSEDecoder()
        lines = [": this is a comment", "data: hello", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].data == "hello"

    def test_comment_only_no_event(self) -> None:
        decoder = SSEDecoder()
        lines = [": comment only", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 0

    def test_empty_data_field(self) -> None:
        decoder = SSEDecoder()
        lines = ["data:", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].data == ""

    def test_field_with_no_space_after_colon(self) -> None:
        decoder = SSEDecoder()
        lines = ["data:no-space", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].data == "no-space"

    def test_retry_field(self) -> None:
        decoder = SSEDecoder()
        lines = ["retry: 5000", "data: hello", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].retry == 5000
        assert events[0].data == "hello"

    def test_retry_non_numeric_ignored(self) -> None:
        decoder = SSEDecoder()
        lines = ["retry: abc", "data: hello", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].retry is None

    def test_multiple_events(self) -> None:
        decoder = SSEDecoder()
        lines = [
            "event: batch",
            "data: first",
            "",
            "event: ping",
            "data:",
            "",
        ]
        events = list(decoder.decode(lines))
        assert len(events) == 2
        assert events[0].event == "batch"
        assert events[0].data == "first"
        assert events[1].event == "ping"

    def test_id_persists_across_events(self) -> None:
        decoder = SSEDecoder()
        lines = [
            "id: 10",
            "data: first",
            "",
            "data: second",
            "",
        ]
        events = list(decoder.decode(lines))
        assert events[0].id == "10"
        assert events[1].id == "10"

    def test_id_updated(self) -> None:
        decoder = SSEDecoder()
        lines = [
            "id: 10",
            "data: first",
            "",
            "id: 20",
            "data: second",
            "",
        ]
        events = list(decoder.decode(lines))
        assert events[0].id == "10"
        assert events[1].id == "20"

    def test_bom_stripped(self) -> None:
        decoder = SSEDecoder()
        lines = ["﻿data: hello", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].data == "hello"

    def test_unknown_field_ignored(self) -> None:
        decoder = SSEDecoder()
        lines = ["foo: bar", "data: hello", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].data == "hello"

    def test_line_with_no_colon(self) -> None:
        decoder = SSEDecoder()
        lines = ["justtext", "data: hello", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 1
        assert events[0].data == "hello"

    def test_empty_lines_between_events(self) -> None:
        decoder = SSEDecoder()
        lines = ["data: first", "", "", "data: second", ""]
        events = list(decoder.decode(lines))
        assert len(events) == 2

    def test_no_trailing_empty_line(self) -> None:
        decoder = SSEDecoder()
        lines = ["data: hello"]
        events = list(decoder.decode(lines))
        assert len(events) == 0

    def test_event_type_reset_after_dispatch(self) -> None:
        decoder = SSEDecoder()
        lines = [
            "event: batch",
            "data: first",
            "",
            "data: second",
            "",
        ]
        events = list(decoder.decode(lines))
        assert events[0].event == "batch"
        assert events[1].event == ""

    def test_data_with_colon(self) -> None:
        decoder = SSEDecoder()
        lines = ['data: {"key": "value:with:colons"}', ""]
        events = list(decoder.decode(lines))
        assert events[0].data == '{"key": "value:with:colons"}'

    def test_last_event_id_property(self) -> None:
        decoder = SSEDecoder()
        assert decoder.last_event_id == ""
        list(decoder.decode(["id: 42", "data: x", ""]))
        assert decoder.last_event_id == "42"

    def test_id_with_null_char_ignored(self) -> None:
        decoder = SSEDecoder()
        list(decoder.decode(["id: 10", "data: first", ""]))
        assert decoder.last_event_id == "10"
        list(decoder.decode(["id: bad\0id", "data: second", ""]))
        assert decoder.last_event_id == "10"


def _make_sync_response_lines(lines: list[str]) -> Iterator[str]:
    yield from lines


async def _make_async_response_lines(lines: list[str]) -> AsyncIterator[str]:
    for line in lines:
        yield line


class TestStream:
    def test_iteration(self) -> None:
        lines = ["event: batch", 'data: {"n": 1}', "id: 1", "", "event: batch", 'data: {"n": 2}', "id: 2", ""]
        response = MagicMock()
        response.iter_lines.return_value = _make_sync_response_lines(lines)
        response.close = MagicMock()

        with Stream(response) as stream:
            events = list(stream)

        assert len(events) == 2
        assert events[0].data == '{"n": 1}'
        assert events[1].data == '{"n": 2}'
        response.close.assert_called_once()

    def test_close_without_context_manager(self) -> None:
        response = MagicMock()
        response.iter_lines.return_value = iter([])
        response.close = MagicMock()

        stream = Stream(response)
        stream.close()
        response.close.assert_called_once()

    def test_ping_events_included(self) -> None:
        lines = ["event: ping", "data:", "", "event: batch", "data: hello", ""]
        response = MagicMock()
        response.iter_lines.return_value = _make_sync_response_lines(lines)
        response.close = MagicMock()

        with Stream(response) as stream:
            events = list(stream)

        assert len(events) == 2
        assert events[0].event == "ping"
        assert events[1].event == "batch"

    def test_last_event_id(self) -> None:
        lines = ["id: 99", "data: x", ""]
        response = MagicMock()
        response.iter_lines.return_value = _make_sync_response_lines(lines)
        response.close = MagicMock()

        stream = Stream(response)
        list(stream)
        assert stream.last_event_id == "99"
        stream.close()


class TestAsyncStream:
    @pytest.mark.asyncio()
    async def test_iteration(self) -> None:
        lines = ["event: batch", 'data: {"n": 1}', "id: 1", "", "event: batch", 'data: {"n": 2}', "id: 2", ""]
        response = MagicMock()
        response.aiter_lines.return_value = _make_async_response_lines(lines)
        response.aclose = AsyncMock()

        async with AsyncStream(response) as stream:
            events = [event async for event in stream]

        assert len(events) == 2
        assert events[0].data == '{"n": 1}'
        assert events[1].data == '{"n": 2}'
        response.aclose.assert_called_once()

    @pytest.mark.asyncio()
    async def test_close_without_context_manager(self) -> None:
        response = MagicMock()
        response.aiter_lines.return_value = _make_async_response_lines([])
        response.aclose = AsyncMock()

        stream = AsyncStream(response)
        await stream.close()
        response.aclose.assert_called_once()

    @pytest.mark.asyncio()
    async def test_last_event_id(self) -> None:
        lines = ["id: 55", "data: x", ""]
        response = MagicMock()
        response.aiter_lines.return_value = _make_async_response_lines(lines)
        response.aclose = AsyncMock()

        stream = AsyncStream(response)
        async for _ in stream:
            pass
        assert stream.last_event_id == "55"
        await stream.close()
