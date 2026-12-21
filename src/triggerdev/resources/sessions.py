"""Sessions resource client."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, overload

if TYPE_CHECKING:
    import httpx2
    from pydantic import AwareDatetime, JsonValue

    from triggerdev.types.sessions import SessionTriggerConfig

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev._url import quote
from triggerdev.types.sessions import (
    CloseSessionRequestBody,
    CreatedSessionResponseBody,
    CreateSessionRequestBody,
    ListSessionsResult,
    SessionObject,
    UpdateSessionRequestBody,
)

_List = list

_CREATE_SENTINEL = object()


def _build_sessions_filter_params(
    *,
    session_type: _List[str] | None = None,
    tags: _List[str] | None = None,
    task_identifier: _List[str] | None = None,
    external_id: str | None = None,
    status: _List[str] | None = None,
    created_at_from: str | datetime | None = None,
    created_at_to: str | datetime | None = None,
    created_at_period: str | None = None,
    page_size: int | None = None,
    cursor_after: str | None = None,
    cursor_before: str | None = None,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    if session_type is not None:
        params["filter[type]"] = ",".join(session_type)
    if tags is not None:
        params["filter[tags]"] = ",".join(tags)
    if task_identifier is not None:
        params["filter[taskIdentifier]"] = ",".join(task_identifier)
    if external_id is not None:
        params["filter[externalId]"] = external_id
    if status is not None:
        params["filter[status]"] = ",".join(status)
    if created_at_from is not None:
        val = created_at_from.isoformat() if isinstance(created_at_from, datetime) else created_at_from
        params["filter[createdAt][from]"] = val
    if created_at_to is not None:
        val = created_at_to.isoformat() if isinstance(created_at_to, datetime) else created_at_to
        params["filter[createdAt][to]"] = val
    if created_at_period is not None:
        params["filter[createdAt][period]"] = created_at_period
    if page_size is not None:
        params["page[size]"] = page_size
    if cursor_after is not None:
        params["page[after]"] = cursor_after
    if cursor_before is not None:
        params["page[before]"] = cursor_before

    return params


def _resolve_create_body(
    body: CreateSessionRequestBody | None,
    type: Any,  # noqa: A002, ANN401
    task_identifier: Any,  # noqa: ANN401
    trigger_config: Any,  # noqa: ANN401
    external_id: str | None,
    tags: _List[str] | None,
    metadata: dict[str, Any] | None,
    expires_at: Any,  # noqa: ANN401
) -> dict[str, Any]:
    has_kwargs = type is not _CREATE_SENTINEL
    if body is not None and has_kwargs:
        raise ValueError("Cannot pass both 'body' and flat keyword arguments.")
    if body is not None:
        return body.model_dump(by_alias=True, exclude_none=True)
    if has_kwargs:
        raw: dict[str, Any] = {"type": type}
        raw["taskIdentifier"] = task_identifier
        raw["triggerConfig"] = trigger_config
        if external_id is not None:
            raw["externalId"] = external_id
        if tags is not None:
            raw["tags"] = tags
        if metadata is not None:
            raw["metadata"] = metadata
        if expires_at is not None:
            raw["expiresAt"] = expires_at
        return CreateSessionRequestBody.model_validate(raw).model_dump(by_alias=True, exclude_none=True)
    msg = "Either 'body' or the required flat kwargs must be provided."
    raise TypeError(msg)


def _resolve_update_body(
    body: UpdateSessionRequestBody | None,
    tags: Any,  # noqa: ANN401
    metadata: Any,  # noqa: ANN401
    external_id: Any,  # noqa: ANN401
) -> dict[str, Any]:
    has_kwargs = any(v is not _CREATE_SENTINEL for v in (tags, metadata, external_id))
    if body is not None and has_kwargs:
        raise ValueError("Cannot pass both 'body' and flat keyword arguments.")
    if body is not None:
        return body.model_dump(by_alias=True, exclude_none=True)
    if has_kwargs:
        kwargs: dict[str, Any] = {}
        if tags is not _CREATE_SENTINEL:
            kwargs["tags"] = tags
        if metadata is not _CREATE_SENTINEL:
            kwargs["metadata"] = metadata
        if external_id is not _CREATE_SENTINEL:
            kwargs["external_id"] = external_id
        return UpdateSessionRequestBody(**kwargs).model_dump(by_alias=True, exclude_none=True)
    return {}


def _resolve_close_body(
    body: CloseSessionRequestBody | None,
    reason: str | None,
) -> dict[str, Any] | None:
    has_kwargs = reason is not None
    if body is not None and has_kwargs:
        raise ValueError("Cannot pass both 'body' and flat keyword arguments.")
    if body is not None:
        return body.model_dump(by_alias=True, exclude_none=True)
    if has_kwargs:
        return CloseSessionRequestBody(reason=reason).model_dump(by_alias=True, exclude_none=True)
    return None


class Sessions(SyncAPIResource):
    """Methods for managing sessions."""

    @overload
    def create(
        self,
        *,
        body: CreateSessionRequestBody,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreatedSessionResponseBody: ...

    @overload
    def create(
        self,
        *,
        type: str,
        task_identifier: str,
        trigger_config: SessionTriggerConfig,
        external_id: str | None = None,
        tags: _List[str] | None = None,
        metadata: dict[str, JsonValue] | None = None,
        expires_at: AwareDatetime | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreatedSessionResponseBody: ...

    def create(
        self,
        *,
        body: CreateSessionRequestBody | None = None,
        type: Any = _CREATE_SENTINEL,  # noqa: A002
        task_identifier: Any = _CREATE_SENTINEL,
        trigger_config: Any = _CREATE_SENTINEL,
        external_id: str | None = None,
        tags: _List[str] | None = None,
        metadata: dict[str, Any] | None = None,
        expires_at: Any = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreatedSessionResponseBody:
        """Create a new session.

        Can be called with a body model or flat keyword arguments:
            create(body=CreateSessionRequestBody(...))
            create(type="SEQUENCE", task_identifier="task", trigger_config=config)

        Args:
            body: The session creation request body.
            type: Session type (e.g., "SEQUENCE").
            task_identifier: Task identifier to run.
            trigger_config: Trigger configuration.
            external_id: External identifier.
            tags: Session tags.
            metadata: Key-value metadata.
            expires_at: Expiration timestamp.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_create_body(
            body,
            type,
            task_identifier,
            trigger_config,
            external_id,
            tags,
            metadata,
            expires_at,
        )
        return self._request(
            "POST",
            "/api/v1/sessions",
            cast_to=CreatedSessionResponseBody,
            body=resolved,
            timeout=timeout,
        )

    def list(
        self,
        *,
        session_type: _List[str] | None = None,
        tags: _List[str] | None = None,
        task_identifier: _List[str] | None = None,
        external_id: str | None = None,
        status: _List[str] | None = None,
        created_at_from: str | datetime | None = None,
        created_at_to: str | datetime | None = None,
        created_at_period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncCursorPage[SessionObject]:
        """List sessions with optional filters.

        Args:
            session_type: Filter by session type.
            tags: Filter by tags.
            task_identifier: Filter by task identifier.
            external_id: Filter by external identifier.
            status: Filter by session status.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of session objects.
        """
        params = _build_sessions_filter_params(
            session_type=session_type,
            tags=tags,
            task_identifier=task_identifier,
            external_id=external_id,
            status=status,
            created_at_from=created_at_from,
            created_at_to=created_at_to,
            created_at_period=created_at_period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = self._request(
            "GET",
            "/api/v1/sessions",
            cast_to=ListSessionsResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return SyncCursorPage[SessionObject].from_response(
            data=result.data,
            next_cursor=pagination.next if pagination else None,
            previous_cursor=pagination.previous if pagination else None,
            make_next=lambda cursor: self.list(
                session_type=session_type,
                tags=tags,
                task_identifier=task_identifier,
                external_id=external_id,
                status=status,
                created_at_from=created_at_from,
                created_at_to=created_at_to,
                created_at_period=created_at_period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    def retrieve(
        self,
        session_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject:
        """Retrieve a session by ID.

        Args:
            session_id: The session identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The session object.
        """
        return self._request(
            "GET",
            f"/api/v1/sessions/{quote(session_id)}",
            cast_to=SessionObject,
            timeout=timeout,
        )

    @overload
    def update(
        self,
        session_id: str,
        *,
        body: UpdateSessionRequestBody,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject: ...

    @overload
    def update(
        self,
        session_id: str,
        *,
        tags: _List[str] | None = ...,
        metadata: dict[str, JsonValue] | None = ...,
        external_id: str | None = ...,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject: ...

    def update(
        self,
        session_id: str,
        *,
        body: UpdateSessionRequestBody | None = None,
        tags: Any = _CREATE_SENTINEL,
        metadata: Any = _CREATE_SENTINEL,
        external_id: Any = _CREATE_SENTINEL,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject:
        """Update a session.

        Can be called with a body model or flat keyword arguments:
            update("session_id", body=UpdateSessionRequestBody(tags=["t"]))
            update("session_id", tags=["t"], external_id="ext")

        Args:
            session_id: The session identifier.
            body: The session update request body.
            tags: Updated tags.
            metadata: Updated metadata.
            external_id: Updated external ID.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_update_body(body, tags, metadata, external_id)
        return self._request(
            "PATCH",
            f"/api/v1/sessions/{quote(session_id)}",
            cast_to=SessionObject,
            body=resolved,
            timeout=timeout,
        )

    @overload
    def close(
        self,
        session_id: str,
        *,
        body: CloseSessionRequestBody,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject: ...

    @overload
    def close(
        self,
        session_id: str,
        *,
        reason: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject: ...

    def close(
        self,
        session_id: str,
        *,
        body: CloseSessionRequestBody | None = None,
        reason: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject:
        """Close a session.

        Can be called with a body model or flat keyword arguments:
            close("session_id", body=CloseSessionRequestBody(reason="done"))
            close("session_id", reason="done")

        Args:
            session_id: The session identifier.
            body: Close request body.
            reason: Reason for closing.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_close_body(body, reason)
        return self._request(
            "POST",
            f"/api/v1/sessions/{quote(session_id)}/close",
            cast_to=SessionObject,
            body=resolved,
            timeout=timeout,
        )


class AsyncSessions(AsyncAPIResource):
    """Async methods for managing sessions."""

    @overload
    async def create(
        self,
        *,
        body: CreateSessionRequestBody,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreatedSessionResponseBody: ...

    @overload
    async def create(
        self,
        *,
        type: str,
        task_identifier: str,
        trigger_config: SessionTriggerConfig,
        external_id: str | None = None,
        tags: _List[str] | None = None,
        metadata: dict[str, JsonValue] | None = None,
        expires_at: AwareDatetime | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreatedSessionResponseBody: ...

    async def create(
        self,
        *,
        body: CreateSessionRequestBody | None = None,
        type: Any = _CREATE_SENTINEL,  # noqa: A002
        task_identifier: Any = _CREATE_SENTINEL,
        trigger_config: Any = _CREATE_SENTINEL,
        external_id: str | None = None,
        tags: _List[str] | None = None,
        metadata: dict[str, Any] | None = None,
        expires_at: Any = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreatedSessionResponseBody:
        """Create a new session.

        Can be called with a body model or flat keyword arguments:
            await create(body=CreateSessionRequestBody(...))
            await create(type="SEQUENCE", task_identifier="task", trigger_config=config)

        Args:
            body: The session creation request body.
            type: Session type (e.g., "SEQUENCE").
            task_identifier: Task identifier to run.
            trigger_config: Trigger configuration.
            external_id: External identifier.
            tags: Session tags.
            metadata: Key-value metadata.
            expires_at: Expiration timestamp.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_create_body(
            body,
            type,
            task_identifier,
            trigger_config,
            external_id,
            tags,
            metadata,
            expires_at,
        )
        return await self._request(
            "POST",
            "/api/v1/sessions",
            cast_to=CreatedSessionResponseBody,
            body=resolved,
            timeout=timeout,
        )

    async def list(
        self,
        *,
        session_type: _List[str] | None = None,
        tags: _List[str] | None = None,
        task_identifier: _List[str] | None = None,
        external_id: str | None = None,
        status: _List[str] | None = None,
        created_at_from: str | datetime | None = None,
        created_at_to: str | datetime | None = None,
        created_at_period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncCursorPage[SessionObject]:
        """List sessions with optional filters.

        Args:
            session_type: Filter by session type.
            tags: Filter by tags.
            task_identifier: Filter by task identifier.
            external_id: Filter by external identifier.
            status: Filter by session status.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of session objects.
        """
        params = _build_sessions_filter_params(
            session_type=session_type,
            tags=tags,
            task_identifier=task_identifier,
            external_id=external_id,
            status=status,
            created_at_from=created_at_from,
            created_at_to=created_at_to,
            created_at_period=created_at_period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = await self._request(
            "GET",
            "/api/v1/sessions",
            cast_to=ListSessionsResult,
            params=params or None,
            timeout=timeout,
        )
        pagination = result.pagination
        return AsyncCursorPage[SessionObject].from_response(
            data=result.data,
            next_cursor=pagination.next if pagination else None,
            previous_cursor=pagination.previous if pagination else None,
            make_next=lambda cursor: self.list(
                session_type=session_type,
                tags=tags,
                task_identifier=task_identifier,
                external_id=external_id,
                status=status,
                created_at_from=created_at_from,
                created_at_to=created_at_to,
                created_at_period=created_at_period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    async def retrieve(
        self,
        session_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject:
        """Retrieve a session by ID.

        Args:
            session_id: The session identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The session object.
        """
        return await self._request(
            "GET",
            f"/api/v1/sessions/{quote(session_id)}",
            cast_to=SessionObject,
            timeout=timeout,
        )

    @overload
    async def update(
        self,
        session_id: str,
        *,
        body: UpdateSessionRequestBody,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject: ...

    @overload
    async def update(
        self,
        session_id: str,
        *,
        tags: _List[str] | None = ...,
        metadata: dict[str, JsonValue] | None = ...,
        external_id: str | None = ...,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject: ...

    async def update(
        self,
        session_id: str,
        *,
        body: UpdateSessionRequestBody | None = None,
        tags: Any = _CREATE_SENTINEL,
        metadata: Any = _CREATE_SENTINEL,
        external_id: Any = _CREATE_SENTINEL,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject:
        """Update a session.

        Can be called with a body model or flat keyword arguments:
            await update("session_id", body=UpdateSessionRequestBody(tags=["t"]))
            await update("session_id", tags=["t"], external_id="ext")

        Args:
            session_id: The session identifier.
            body: The session update request body.
            tags: Updated tags.
            metadata: Updated metadata.
            external_id: Updated external ID.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_update_body(body, tags, metadata, external_id)
        return await self._request(
            "PATCH",
            f"/api/v1/sessions/{quote(session_id)}",
            cast_to=SessionObject,
            body=resolved,
            timeout=timeout,
        )

    @overload
    async def close(
        self,
        session_id: str,
        *,
        body: CloseSessionRequestBody,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject: ...

    @overload
    async def close(
        self,
        session_id: str,
        *,
        reason: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject: ...

    async def close(
        self,
        session_id: str,
        *,
        body: CloseSessionRequestBody | None = None,
        reason: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SessionObject:
        """Close a session.

        Can be called with a body model or flat keyword arguments:
            await close("session_id", body=CloseSessionRequestBody(reason="done"))
            await close("session_id", reason="done")

        Args:
            session_id: The session identifier.
            body: Close request body.
            reason: Reason for closing.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_close_body(body, reason)
        return await self._request(
            "POST",
            f"/api/v1/sessions/{quote(session_id)}/close",
            cast_to=SessionObject,
            body=resolved,
            timeout=timeout,
        )
