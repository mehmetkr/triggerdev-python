"""Sessions resource client."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev.types.sessions import (
    CloseSessionRequestBody,
    CreatedSessionResponseBody,
    CreateSessionRequestBody,
    ListSessionsResult,
    SessionObject,
    UpdateSessionRequestBody,
)

_List = list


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


class Sessions(SyncAPIResource):
    """Methods for managing sessions."""

    def create(
        self,
        *,
        body: CreateSessionRequestBody,
    ) -> CreatedSessionResponseBody:
        """Create a new session

        Args:
            body: The session creation request body.

        Returns:
            The created session response with its ID.
        """
        return self._request(
            "POST",
            "/api/v1/sessions",
            cast_to=CreatedSessionResponseBody,
            body=body.model_dump(by_alias=True, exclude_none=True),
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
    ) -> SyncCursorPage[SessionObject]:
        """List sessions with optional filters

        Args:
            session_type: Filter by session types.
            tags: Filter by tags.
            task_identifier: Filter by task identifiers.
            external_id: Filter by external ID.
            status: Filter by statuses.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by a named time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.

        Returns:
            A page of session objects. Use ``auto_paging_iter()`` to iterate
            across all pages automatically.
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

    def retrieve(self, session_id: str) -> SessionObject:
        """Retrieve a session by ID

        Args:
            session_id: The session identifier.

        Returns:
            The session object.
        """
        return self._request(
            "GET",
            f"/api/v1/sessions/{session_id}",
            cast_to=SessionObject,
        )

    def update(
        self,
        session_id: str,
        *,
        body: UpdateSessionRequestBody,
    ) -> SessionObject:
        """Update a session

        Args:
            session_id: The session identifier.
            body: The session update request body.

        Returns:
            The updated session object.
        """
        return self._request(
            "PATCH",
            f"/api/v1/sessions/{session_id}",
            cast_to=SessionObject,
            body=body.model_dump(by_alias=True, exclude_none=True),
        )

    def close(
        self,
        session_id: str,
        *,
        body: CloseSessionRequestBody | None = None,
    ) -> SessionObject:
        """Close a session

        Args:
            session_id: The session identifier.
            body: Optional close request body with reason or metadata.

        Returns:
            The closed session object.
        """
        return self._request(
            "POST",
            f"/api/v1/sessions/{session_id}/close",
            cast_to=SessionObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else None,
        )


class AsyncSessions(AsyncAPIResource):
    """Async methods for managing sessions."""

    async def create(
        self,
        *,
        body: CreateSessionRequestBody,
    ) -> CreatedSessionResponseBody:
        """Create a new session

        Args:
            body: The session creation request body.

        Returns:
            The created session response with its ID.
        """
        return await self._request(
            "POST",
            "/api/v1/sessions",
            cast_to=CreatedSessionResponseBody,
            body=body.model_dump(by_alias=True, exclude_none=True),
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
    ) -> AsyncCursorPage[SessionObject]:
        """List sessions with optional filters

        Args:
            session_type: Filter by session types.
            tags: Filter by tags.
            task_identifier: Filter by task identifiers.
            external_id: Filter by external ID.
            status: Filter by statuses.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by a named time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.

        Returns:
            A page of session objects. Use ``auto_paging_iter()`` to iterate
            across all pages automatically.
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

    async def retrieve(self, session_id: str) -> SessionObject:
        """Retrieve a session by ID

        Args:
            session_id: The session identifier.

        Returns:
            The session object.
        """
        return await self._request(
            "GET",
            f"/api/v1/sessions/{session_id}",
            cast_to=SessionObject,
        )

    async def update(
        self,
        session_id: str,
        *,
        body: UpdateSessionRequestBody,
    ) -> SessionObject:
        """Update a session

        Args:
            session_id: The session identifier.
            body: The session update request body.

        Returns:
            The updated session object.
        """
        return await self._request(
            "PATCH",
            f"/api/v1/sessions/{session_id}",
            cast_to=SessionObject,
            body=body.model_dump(by_alias=True, exclude_none=True),
        )

    async def close(
        self,
        session_id: str,
        *,
        body: CloseSessionRequestBody | None = None,
    ) -> SessionObject:
        """Close a session

        Args:
            session_id: The session identifier.
            body: Optional close request body with reason or metadata.

        Returns:
            The closed session object.
        """
        return await self._request(
            "POST",
            f"/api/v1/sessions/{session_id}/close",
            cast_to=SessionObject,
            body=body.model_dump(by_alias=True, exclude_none=True) if body is not None else None,
        )
