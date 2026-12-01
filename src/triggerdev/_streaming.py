"""SSE parser and stream wrappers for Trigger.dev session channels."""

from __future__ import annotations

import contextlib
import dataclasses
import json
from typing import TYPE_CHECKING, Generic, TypeVar

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Iterator

_BOM = "﻿"

_EventT = TypeVar("_EventT")


@dataclasses.dataclass(frozen=True, slots=True)
class ServerSentEvent:
    """A single server-sent event parsed from an SSE stream."""

    event: str = ""
    data: str = ""
    id: str = ""
    retry: int | None = None

    def json(self) -> object:
        """Parse the data field as JSON."""
        try:
            return json.loads(self.data)
        except json.JSONDecodeError as exc:
            raise ValueError(f"SSE data is not valid JSON: {exc}") from exc


class SSEDecoder:
    """Stateful decoder that converts lines into ServerSentEvent objects.

    Implements the W3C EventSource parsing algorithm.
    """

    _event: str
    _data: list[str]
    _last_event_id: str
    _retry: int | None
    _first_line: bool

    def __init__(self) -> None:
        self._event = ""
        self._data = []
        self._last_event_id = ""
        self._retry = None
        self._first_line = True

    @property
    def last_event_id(self) -> str:
        return self._last_event_id

    def decode(self, lines: list[str] | Iterator[str]) -> Iterator[ServerSentEvent]:
        for line in lines:
            if self._first_line:
                line = line.lstrip(_BOM)
                self._first_line = False
            event = self._process_line(line)
            if event is not None:
                yield event

    async def adecode(self, lines: AsyncIterator[str]) -> AsyncIterator[ServerSentEvent]:
        async for line in lines:
            if self._first_line:
                line = line.lstrip(_BOM)
                self._first_line = False
            event = self._process_line(line)
            if event is not None:
                yield event

    def _process_line(self, line: str) -> ServerSentEvent | None:
        if line == "":
            return self._dispatch_event()

        if line.startswith(":"):
            return None

        if ":" in line:
            field, _, value = line.partition(":")
            if value.startswith(" "):
                value = value[1:]
        else:
            field = line
            value = ""

        if field == "event":
            self._event = value
        elif field == "data":
            self._data.append(value)
        elif field == "id":
            if "\0" not in value:
                self._last_event_id = value
        elif field == "retry":
            with contextlib.suppress(ValueError):
                self._retry = int(value)

        return None

    def _dispatch_event(self) -> ServerSentEvent | None:
        if not self._data and not self._event:
            return None

        event = ServerSentEvent(
            event=self._event,
            data="\n".join(self._data),
            id=self._last_event_id,
            retry=self._retry,
        )
        self._event = ""
        self._data = []
        self._retry = None
        return event


class Stream(Generic[_EventT]):
    """Sync SSE stream with iteration and context manager support."""

    _response: object
    _decoder: SSEDecoder

    def __init__(self, response: object) -> None:
        self._response = response
        self._decoder = SSEDecoder()

    @property
    def last_event_id(self) -> str:
        return self._decoder.last_event_id

    def __iter__(self) -> Iterator[ServerSentEvent]:
        response = self._response
        lines: Iterator[str] = response.iter_lines()  # type: ignore[attr-defined]
        yield from self._decoder.decode(lines)  # pyright: ignore[reportUnknownArgumentType]

    def __enter__(self) -> Stream[_EventT]:
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()

    def close(self) -> None:
        response = self._response
        response.close()  # type: ignore[attr-defined]


class AsyncStream(Generic[_EventT]):
    """Async SSE stream with iteration and context manager support."""

    _response: object
    _decoder: SSEDecoder

    def __init__(self, response: object) -> None:
        self._response = response
        self._decoder = SSEDecoder()

    @property
    def last_event_id(self) -> str:
        return self._decoder.last_event_id

    async def __aiter__(self) -> AsyncIterator[ServerSentEvent]:
        response = self._response
        lines: AsyncIterator[str] = response.aiter_lines()  # type: ignore[attr-defined]
        async for event in self._decoder.adecode(lines):  # pyright: ignore[reportUnknownArgumentType]
            yield event

    async def __aenter__(self) -> AsyncStream[_EventT]:
        return self

    async def __aexit__(self, *_args: object) -> None:
        await self.close()

    async def close(self) -> None:
        response = self._response
        await response.aclose()  # type: ignore[attr-defined]
