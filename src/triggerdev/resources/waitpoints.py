"""Waitpoints resource client."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, overload

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev._url import quote
from triggerdev.types.waitpoints import (
    CompleteWaitpointTokenRequest,
    CompleteWaitpointTokenResponse,
    CreateWaitpointTokenRequest,
    CreateWaitpointTokenResponse,
    ListWaitpointTokensResult,
    WaitpointTokenObject,
)

_List = list


def _build_waitpoints_filter_params(
    *,
    status: _List[str] | None = None,
    idempotency_key: str | None = None,
    tags: _List[str] | None = None,
    created_at_from: str | datetime | None = None,
    created_at_to: str | datetime | None = None,
    created_at_period: str | None = None,
    page_size: int | None = None,
    cursor_after: str | None = None,
    cursor_before: str | None = None,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    if status is not None:
        params["filter[status]"] = ",".join(status)
    if idempotency_key is not None:
        params["filter[idempotencyKey]"] = idempotency_key
    if tags is not None:
        params["filter[tags]"] = ",".join(tags)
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


def _resolve_create_token_body(
    body: CreateWaitpointTokenRequest | None,
    idempotency_key: str | None,
    idempotency_key_ttl: str | None,
    token_timeout: str | None,
    tags: str | _List[str] | None,
) -> dict[str, Any] | None:
    has_kwargs = any(v is not None for v in (idempotency_key, idempotency_key_ttl, token_timeout, tags))
    if body is not None and has_kwargs:
        raise ValueError("Cannot pass both 'body' and flat keyword arguments.")
    if body is not None:
        return body.model_dump(by_alias=True, exclude_none=True)
    if has_kwargs:
        raw: dict[str, Any] = {}
        if idempotency_key is not None:
            raw["idempotencyKey"] = idempotency_key
        if idempotency_key_ttl is not None:
            raw["idempotencyKeyTTL"] = idempotency_key_ttl
        if token_timeout is not None:
            raw["timeout"] = token_timeout
        if tags is not None:
            raw["tags"] = tags
        return CreateWaitpointTokenRequest.model_validate(raw).model_dump(by_alias=True, exclude_none=True)
    return None


_COMPLETE_DATA_SENTINEL = object()


class Waitpoints(SyncAPIResource):
    """Methods for managing waitpoint tokens."""

    @overload
    def create_token(
        self,
        *,
        body: CreateWaitpointTokenRequest,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWaitpointTokenResponse: ...

    @overload
    def create_token(
        self,
        *,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        token_timeout: str | None = None,
        tags: str | _List[str] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWaitpointTokenResponse: ...

    def create_token(
        self,
        *,
        body: CreateWaitpointTokenRequest | None = None,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        token_timeout: str | None = None,
        tags: str | _List[str] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWaitpointTokenResponse:
        """Create a waitpoint token.

        Can be called with a body model or flat keyword arguments:
            create_token(body=CreateWaitpointTokenRequest(...))
            create_token(idempotency_key="key", token_timeout="30s")

        The ``token_timeout`` kwarg maps to the API's ``timeout`` field.

        Args:
            body: Token creation request body.
            idempotency_key: Idempotency key for the token.
            idempotency_key_ttl: TTL for the idempotency key.
            token_timeout: Timeout duration for the token (maps to API ``timeout``).
            tags: Tags to attach to the token.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_create_token_body(body, idempotency_key, idempotency_key_ttl, token_timeout, tags)
        return self._request(
            "POST",
            "/api/v1/waitpoints/tokens",
            cast_to=CreateWaitpointTokenResponse,
            body=resolved,
            timeout=timeout,
        )

    def list_tokens(
        self,
        *,
        status: _List[str] | None = None,
        idempotency_key: str | None = None,
        tags: _List[str] | None = None,
        created_at_from: str | datetime | None = None,
        created_at_to: str | datetime | None = None,
        created_at_period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncCursorPage[WaitpointTokenObject]:
        """List waitpoint tokens with optional filters.

        Args:
            status: Filter by token status.
            idempotency_key: Filter by idempotency key.
            tags: Filter by tags.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of waitpoint token objects.
        """
        params = _build_waitpoints_filter_params(
            status=status,
            idempotency_key=idempotency_key,
            tags=tags,
            created_at_from=created_at_from,
            created_at_to=created_at_to,
            created_at_period=created_at_period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = self._request(
            "GET",
            "/api/v1/waitpoints/tokens",
            cast_to=ListWaitpointTokensResult,
            params=params or None,
            timeout=timeout,
        )
        return SyncCursorPage[WaitpointTokenObject].from_response(
            data=result.data,
            next_cursor=result.pagination.next,
            previous_cursor=result.pagination.previous,
            make_next=lambda cursor: self.list_tokens(
                status=status,
                idempotency_key=idempotency_key,
                tags=tags,
                created_at_from=created_at_from,
                created_at_to=created_at_to,
                created_at_period=created_at_period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    def complete_token_callback(
        self,
        waitpoint_id: str,
        callback_hash: str,
        *,
        body: dict[str, Any] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse:
        """Complete a waitpoint token via its callback URL.

        Args:
            waitpoint_id: The waitpoint token identifier.
            callback_hash: The callback authentication hash.
            body: Optional payload to pass to the waitpoint.
            timeout: Override the client-level timeout for this request.

        Returns:
            The completion response.
        """
        return self._request(
            "POST",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}/callback/{quote(callback_hash)}",
            cast_to=CompleteWaitpointTokenResponse,
            body=body,
            auth_required=False,
            timeout=timeout,
        )

    @overload
    def complete_token(
        self,
        waitpoint_id: str,
        *,
        body: CompleteWaitpointTokenRequest,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse: ...

    @overload
    def complete_token(
        self,
        waitpoint_id: str,
        *,
        data: Any = ...,  # noqa: ANN401
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse: ...

    def complete_token(
        self,
        waitpoint_id: str,
        *,
        body: CompleteWaitpointTokenRequest | None = None,
        data: Any = _COMPLETE_DATA_SENTINEL,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse:
        """Complete a waitpoint token.

        Can be called with a body model or flat keyword arguments:
            complete_token("wp_id", body=CompleteWaitpointTokenRequest(data=...))
            complete_token("wp_id", data={"result": 42})

        Args:
            waitpoint_id: The waitpoint token identifier.
            body: Completion request body.
            data: Data payload to send (flat kwarg alternative).
            timeout: Override the client-level timeout for this request.
        """
        has_kwargs = data is not _COMPLETE_DATA_SENTINEL
        if body is not None and has_kwargs:
            raise ValueError("Cannot pass both 'body' and flat keyword arguments.")
        if body is not None:
            resolved = body.model_dump(by_alias=True, exclude_none=True)
        elif has_kwargs:
            resolved = CompleteWaitpointTokenRequest(data=data).model_dump(by_alias=True, exclude_none=True)
        else:
            resolved = None
        return self._request(
            "POST",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}/complete",
            cast_to=CompleteWaitpointTokenResponse,
            body=resolved,
            timeout=timeout,
        )

    def retrieve_token(
        self,
        waitpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WaitpointTokenObject:
        """Retrieve a waitpoint token by ID.

        Args:
            waitpoint_id: The waitpoint token identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The waitpoint token object.
        """
        return self._request(
            "GET",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}",
            cast_to=WaitpointTokenObject,
            timeout=timeout,
        )


class AsyncWaitpoints(AsyncAPIResource):
    """Async methods for managing waitpoint tokens."""

    @overload
    async def create_token(
        self,
        *,
        body: CreateWaitpointTokenRequest,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWaitpointTokenResponse: ...

    @overload
    async def create_token(
        self,
        *,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        token_timeout: str | None = None,
        tags: str | _List[str] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWaitpointTokenResponse: ...

    async def create_token(
        self,
        *,
        body: CreateWaitpointTokenRequest | None = None,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        token_timeout: str | None = None,
        tags: str | _List[str] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWaitpointTokenResponse:
        """Create a waitpoint token.

        Can be called with a body model or flat keyword arguments:
            await create_token(body=CreateWaitpointTokenRequest(...))
            await create_token(idempotency_key="key", token_timeout="30s")

        The ``token_timeout`` kwarg maps to the API's ``timeout`` field.

        Args:
            body: Token creation request body.
            idempotency_key: Idempotency key for the token.
            idempotency_key_ttl: TTL for the idempotency key.
            token_timeout: Timeout duration for the token (maps to API ``timeout``).
            tags: Tags to attach to the token.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_create_token_body(body, idempotency_key, idempotency_key_ttl, token_timeout, tags)
        return await self._request(
            "POST",
            "/api/v1/waitpoints/tokens",
            cast_to=CreateWaitpointTokenResponse,
            body=resolved,
            timeout=timeout,
        )

    async def list_tokens(
        self,
        *,
        status: _List[str] | None = None,
        idempotency_key: str | None = None,
        tags: _List[str] | None = None,
        created_at_from: str | datetime | None = None,
        created_at_to: str | datetime | None = None,
        created_at_period: str | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncCursorPage[WaitpointTokenObject]:
        """List waitpoint tokens with optional filters.

        Args:
            status: Filter by token status.
            idempotency_key: Filter by idempotency key.
            tags: Filter by tags.
            created_at_from: Filter by creation date lower bound.
            created_at_to: Filter by creation date upper bound.
            created_at_period: Filter by relative time period.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of waitpoint token objects.
        """
        params = _build_waitpoints_filter_params(
            status=status,
            idempotency_key=idempotency_key,
            tags=tags,
            created_at_from=created_at_from,
            created_at_to=created_at_to,
            created_at_period=created_at_period,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = await self._request(
            "GET",
            "/api/v1/waitpoints/tokens",
            cast_to=ListWaitpointTokensResult,
            params=params or None,
            timeout=timeout,
        )
        return AsyncCursorPage[WaitpointTokenObject].from_response(
            data=result.data,
            next_cursor=result.pagination.next,
            previous_cursor=result.pagination.previous,
            make_next=lambda cursor: self.list_tokens(
                status=status,
                idempotency_key=idempotency_key,
                tags=tags,
                created_at_from=created_at_from,
                created_at_to=created_at_to,
                created_at_period=created_at_period,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    async def complete_token_callback(
        self,
        waitpoint_id: str,
        callback_hash: str,
        *,
        body: dict[str, Any] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse:
        """Complete a waitpoint token via its callback URL.

        Args:
            waitpoint_id: The waitpoint token identifier.
            callback_hash: The callback authentication hash.
            body: Optional payload to pass to the waitpoint.
            timeout: Override the client-level timeout for this request.

        Returns:
            The completion response.
        """
        return await self._request(
            "POST",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}/callback/{quote(callback_hash)}",
            cast_to=CompleteWaitpointTokenResponse,
            body=body,
            auth_required=False,
            timeout=timeout,
        )

    @overload
    async def complete_token(
        self,
        waitpoint_id: str,
        *,
        body: CompleteWaitpointTokenRequest,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse: ...

    @overload
    async def complete_token(
        self,
        waitpoint_id: str,
        *,
        data: Any = ...,  # noqa: ANN401
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse: ...

    async def complete_token(
        self,
        waitpoint_id: str,
        *,
        body: CompleteWaitpointTokenRequest | None = None,
        data: Any = _COMPLETE_DATA_SENTINEL,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CompleteWaitpointTokenResponse:
        """Complete a waitpoint token.

        Can be called with a body model or flat keyword arguments:
            await complete_token("wp_id", body=CompleteWaitpointTokenRequest(data=...))
            await complete_token("wp_id", data={"result": 42})

        Args:
            waitpoint_id: The waitpoint token identifier.
            body: Completion request body.
            data: Data payload to send (flat kwarg alternative).
            timeout: Override the client-level timeout for this request.
        """
        has_kwargs = data is not _COMPLETE_DATA_SENTINEL
        if body is not None and has_kwargs:
            raise ValueError("Cannot pass both 'body' and flat keyword arguments.")
        if body is not None:
            resolved = body.model_dump(by_alias=True, exclude_none=True)
        elif has_kwargs:
            resolved = CompleteWaitpointTokenRequest(data=data).model_dump(by_alias=True, exclude_none=True)
        else:
            resolved = None
        return await self._request(
            "POST",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}/complete",
            cast_to=CompleteWaitpointTokenResponse,
            body=resolved,
            timeout=timeout,
        )

    async def retrieve_token(
        self,
        waitpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WaitpointTokenObject:
        """Retrieve a waitpoint token by ID.

        Args:
            waitpoint_id: The waitpoint token identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The waitpoint token object.
        """
        return await self._request(
            "GET",
            f"/api/v1/waitpoints/tokens/{quote(waitpoint_id)}",
            cast_to=WaitpointTokenObject,
            timeout=timeout,
        )
