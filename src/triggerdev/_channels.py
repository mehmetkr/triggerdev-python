"""Channel client for Trigger.dev session .in/.out endpoints."""

from __future__ import annotations

import asyncio
import logging
import time
from contextlib import asynccontextmanager, contextmanager, suppress
from typing import TYPE_CHECKING, Any, TypedDict

import httpx2

from triggerdev._exceptions import (
    SessionClosedError,
    SessionExpiredError,
    StreamingError,
)
from triggerdev._retry import (
    DEFAULT_MAX_STREAM_RECONNECTS,
    calculate_retry_delay,
    should_retry_status,
)
from triggerdev._streaming import AsyncStream, ServerSentEvent, Stream

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, AsyncIterator, Generator, Iterator

logger = logging.getLogger(__name__)


class SendResult(TypedDict):
    """Typed result from a channel send operation."""

    ok: bool
    seq: int


class ChannelClient:
    """Sync client for session channel operations."""

    _http_client: httpx2.Client
    _base_url: str
    _api_key: str

    def __init__(
        self,
        *,
        http_client: httpx2.Client,
        base_url: str,
        api_key: str,
    ) -> None:
        self._http_client = http_client
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key

    def _url(self, path: str) -> str:
        return f"{self._base_url}/realtime/v1{path}"

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers: dict[str, str] = {"authorization": f"Bearer {self._api_key}"}
        if extra:
            headers.update(extra)
        return headers

    def send(
        self,
        session: str,
        record: dict[str, Any],
        *,
        part_id: str | None = None,
    ) -> SendResult:
        """Append a record to the session's input channel."""
        extra: dict[str, str] = {"content-type": "application/json"}
        if part_id is not None:
            extra["x-part-id"] = part_id

        response = self._http_client.post(
            self._url(f"/sessions/{session}/in/append"),
            json=record,
            headers=self._headers(extra),
        )
        self._raise_for_status(response)
        result: SendResult = response.json()
        return result

    @contextmanager
    def read(
        self,
        session: str,
        *,
        last_event_id: str | None = None,
    ) -> Generator[Stream[ServerSentEvent]]:
        """Read the session's output channel as an SSE stream."""
        extra: dict[str, str] = {"accept": "text/event-stream"}
        if last_event_id is not None:
            extra["last-event-id"] = last_event_id

        response = self._http_client.send(
            self._http_client.build_request(
                "GET",
                self._url(f"/sessions/{session}/out"),
                headers=self._headers(extra),
            ),
            stream=True,
        )
        try:
            self._raise_for_status(response)
            stream: Stream[ServerSentEvent] = Stream(response)
            yield stream
        finally:
            response.close()

    @contextmanager
    def read_with_reconnect(
        self,
        session: str,
        *,
        max_reconnects: int = DEFAULT_MAX_STREAM_RECONNECTS,
    ) -> Generator[ReconnectingStream]:
        """Read with automatic reconnection on transient failures.

        Args:
            session: The session ID.
            max_reconnects: Maximum reconnection attempts before raising.
        """
        yield ReconnectingStream(self, session, max_reconnects)

    def drain(
        self,
        session: str,
        *,
        after_event_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Retrieve all output records without streaming."""
        params: dict[str, str] = {}
        if after_event_id is not None:
            params["afterEventId"] = after_event_id

        response = self._http_client.get(
            self._url(f"/sessions/{session}/out/records"),
            params=params,
            headers=self._headers(),
        )
        self._raise_for_status(response)
        result: list[dict[str, Any]] = response.json()
        return result

    def _raise_for_status(self, response: httpx2.Response) -> None:
        if response.is_success:
            return
        body: object = None
        with suppress(Exception):
            body = response.json()
        if response.status_code == 409:
            raise SessionClosedError(
                "Session is closed.",
                response=response,
                body=body,
            )
        if response.status_code == 400:
            raise SessionExpiredError(
                "Session has expired.",
                response=response,
                body=body,
            )
        response.raise_for_status()


class AsyncChannelClient:
    """Async client for session channel operations."""

    _http_client: httpx2.AsyncClient
    _base_url: str
    _api_key: str

    def __init__(
        self,
        *,
        http_client: httpx2.AsyncClient,
        base_url: str,
        api_key: str,
    ) -> None:
        self._http_client = http_client
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key

    def _url(self, path: str) -> str:
        return f"{self._base_url}/realtime/v1{path}"

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers: dict[str, str] = {"authorization": f"Bearer {self._api_key}"}
        if extra:
            headers.update(extra)
        return headers

    async def send(
        self,
        session: str,
        record: dict[str, Any],
        *,
        part_id: str | None = None,
    ) -> SendResult:
        """Append a record to the session's input channel."""
        extra: dict[str, str] = {"content-type": "application/json"}
        if part_id is not None:
            extra["x-part-id"] = part_id

        response = await self._http_client.post(
            self._url(f"/sessions/{session}/in/append"),
            json=record,
            headers=self._headers(extra),
        )
        self._raise_for_status(response)
        result: SendResult = response.json()
        return result

    async def read(
        self,
        session: str,
        *,
        last_event_id: str | None = None,
    ) -> AsyncStream[ServerSentEvent]:
        """Read the session's output channel as an async SSE stream."""
        extra: dict[str, str] = {"accept": "text/event-stream"}
        if last_event_id is not None:
            extra["last-event-id"] = last_event_id

        response = await self._http_client.send(
            self._http_client.build_request(
                "GET",
                self._url(f"/sessions/{session}/out"),
                headers=self._headers(extra),
            ),
            stream=True,
        )
        try:
            self._raise_for_status(response)
        except Exception:
            await response.aclose()
            raise
        return AsyncStream(response)

    @asynccontextmanager
    async def read_with_reconnect(
        self,
        session: str,
        *,
        max_reconnects: int = DEFAULT_MAX_STREAM_RECONNECTS,
    ) -> AsyncGenerator[AsyncReconnectingStream]:
        """Read with automatic reconnection on transient failures.

        Args:
            session: The session ID.
            max_reconnects: Maximum reconnection attempts before raising.
        """
        yield AsyncReconnectingStream(self, session, max_reconnects)

    async def drain(
        self,
        session: str,
        *,
        after_event_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Retrieve all output records without streaming."""
        params: dict[str, str] = {}
        if after_event_id is not None:
            params["afterEventId"] = after_event_id

        response = await self._http_client.get(
            self._url(f"/sessions/{session}/out/records"),
            params=params,
            headers=self._headers(),
        )
        self._raise_for_status(response)
        result: list[dict[str, Any]] = response.json()
        return result

    def _raise_for_status(self, response: httpx2.Response) -> None:
        if response.is_success:
            return
        body: object = None
        with suppress(Exception):
            body = response.json()
        if response.status_code == 409:
            raise SessionClosedError(
                "Session is closed.",
                response=response,
                body=body,
            )
        if response.status_code == 400:
            raise SessionExpiredError(
                "Session has expired.",
                response=response,
                body=body,
            )
        response.raise_for_status()


def _is_retryable_error(exc: Exception) -> bool:
    if isinstance(exc, httpx2.TransportError):
        return True
    if isinstance(exc, httpx2.HTTPStatusError):
        return should_retry_status(exc.response.status_code)
    return False


class ReconnectingStream:
    """Sync iterator that transparently reconnects on transient failures."""

    def __init__(
        self,
        client: ChannelClient,
        session: str,
        max_reconnects: int,
    ) -> None:
        self._client = client
        self._session = session
        self._max_reconnects = max_reconnects
        self._last_event_id: str | None = None

    def __iter__(self) -> Iterator[ServerSentEvent]:
        reconnects = 0
        while True:
            try:
                with self._client.read(
                    self._session,
                    last_event_id=self._last_event_id,
                ) as stream:
                    for event in stream:
                        if event.id:
                            self._last_event_id = event.id
                        yield event
                    return
            except (SessionClosedError, SessionExpiredError):
                raise
            except Exception as exc:
                if not _is_retryable_error(exc):
                    raise
                reconnects += 1
                if reconnects > self._max_reconnects:
                    raise StreamingError(
                        f"Stream reconnect failed after {reconnects} attempts",
                    ) from exc
                delay = calculate_retry_delay(reconnects - 1)
                if delay is not None:
                    logger.debug(
                        "Reconnecting stream (attempt %d/%d, delay %.1fs)",
                        reconnects,
                        self._max_reconnects,
                        delay,
                    )
                    time.sleep(delay)


class AsyncReconnectingStream:
    """Async iterator that transparently reconnects on transient failures."""

    def __init__(
        self,
        client: AsyncChannelClient,
        session: str,
        max_reconnects: int,
    ) -> None:
        self._client = client
        self._session = session
        self._max_reconnects = max_reconnects
        self._last_event_id: str | None = None

    async def __aiter__(self) -> AsyncIterator[ServerSentEvent]:
        reconnects = 0
        while True:
            try:
                stream = await self._client.read(
                    self._session,
                    last_event_id=self._last_event_id,
                )
                async with stream:
                    async for event in stream:
                        if event.id:
                            self._last_event_id = event.id
                        yield event
                    return
            except (SessionClosedError, SessionExpiredError):
                raise
            except Exception as exc:
                if not _is_retryable_error(exc):
                    raise
                reconnects += 1
                if reconnects > self._max_reconnects:
                    raise StreamingError(
                        f"Stream reconnect failed after {reconnects} attempts",
                    ) from exc
                delay = calculate_retry_delay(reconnects - 1)
                if delay is not None:
                    logger.debug(
                        "Reconnecting stream (attempt %d/%d, delay %.1fs)",
                        reconnects,
                        self._max_reconnects,
                        delay,
                    )
                    await asyncio.sleep(delay)
