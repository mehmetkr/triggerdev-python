"""Webhooks resource client."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, overload

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
from triggerdev._url import quote
from triggerdev.types.webhooks import (
    CancelWebhookWaiterResponse,
    CreateWebhookWaiterRequest,
    CreateWebhookWaiterResponse,
    ListWebhookDeliveriesResult,
    ListWebhookEndpointsResult,
    ReplayWebhookDeliveryResponse,
    RotateWebhookEndpointSecretResponse,
    SetWebhookEndpointSecretResponse,
    WebhookDeliveryListItem,
    WebhookDeliveryObject,
    WebhookEndpointDetailObject,
)

_List = list


def _build_deliveries_filter_params(
    *,
    endpoint: _List[str] | None = None,
    status: _List[str] | None = None,
    period: str | None = None,
    from_date: str | datetime | None = None,
    to_date: str | datetime | None = None,
    page_size: int | None = None,
    cursor_after: str | None = None,
    cursor_before: str | None = None,
) -> dict[str, Any]:
    params: dict[str, Any] = {}

    if endpoint is not None:
        params["filter[endpoint]"] = ",".join(endpoint)
    if status is not None:
        params["filter[status]"] = ",".join(status)
    if period is not None:
        params["filter[period]"] = period
    if from_date is not None:
        val = from_date.isoformat() if isinstance(from_date, datetime) else from_date
        params["filter[from]"] = val
    if to_date is not None:
        val = to_date.isoformat() if isinstance(to_date, datetime) else to_date
        params["filter[to]"] = val
    if page_size is not None:
        params["page[size]"] = page_size
    if cursor_after is not None:
        params["page[after]"] = cursor_after
    if cursor_before is not None:
        params["page[before]"] = cursor_before

    return params


def _resolve_create_waiter_body(
    body: CreateWebhookWaiterRequest | None,
    match: dict[str, Any] | None,
    filter: str | None,  # noqa: A002
    waiter_timeout: str | None,
    tags: str | _List[str] | None,
    idempotency_key: str | None,
    idempotency_key_ttl: str | None,
) -> dict[str, Any]:
    kwarg_vals = (match, filter, waiter_timeout, tags, idempotency_key, idempotency_key_ttl)
    has_kwargs = any(v is not None for v in kwarg_vals)
    if body is not None and has_kwargs:
        raise ValueError("Cannot pass both 'body' and flat keyword arguments.")
    if body is not None:
        return body.model_dump(by_alias=True, exclude_none=True)
    if has_kwargs:
        raw: dict[str, Any] = {}
        if match is not None:
            raw["match"] = match
        if filter is not None:
            raw["filter"] = filter
        if waiter_timeout is not None:
            raw["timeout"] = waiter_timeout
        if tags is not None:
            raw["tags"] = tags
        if idempotency_key is not None:
            raw["idempotencyKey"] = idempotency_key
        if idempotency_key_ttl is not None:
            raw["idempotencyKeyTTL"] = idempotency_key_ttl
        return CreateWebhookWaiterRequest.model_validate(raw).model_dump(by_alias=True, exclude_none=True)
    return CreateWebhookWaiterRequest().model_dump(by_alias=True, exclude_none=True)


class Webhooks(SyncAPIResource):
    """Methods for managing webhook endpoints, deliveries, and waiters."""

    def list_endpoints(
        self,
        *,
        webhook: _List[str] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ListWebhookEndpointsResult:
        """List webhook endpoints.

        Args:
            webhook: Filter by webhook identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The list of webhook endpoints.
        """
        params: dict[str, Any] = {}
        if webhook is not None:
            params["filter[webhook]"] = ",".join(webhook)
        return self._request(
            "GET",
            "/api/v1/webhooks/endpoints",
            cast_to=ListWebhookEndpointsResult,
            params=params or None,
            timeout=timeout,
        )

    def retrieve_endpoint(
        self,
        endpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WebhookEndpointDetailObject:
        """Retrieve a webhook endpoint by ID.

        Args:
            endpoint_id: The endpoint identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The webhook endpoint details.
        """
        return self._request(
            "GET",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}",
            cast_to=WebhookEndpointDetailObject,
            timeout=timeout,
        )

    def enable_endpoint(
        self,
        endpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WebhookEndpointDetailObject:
        """Enable a webhook endpoint.

        Args:
            endpoint_id: The endpoint identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The enabled webhook endpoint.
        """
        return self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/enable",
            cast_to=WebhookEndpointDetailObject,
            timeout=timeout,
        )

    def disable_endpoint(
        self,
        endpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WebhookEndpointDetailObject:
        """Disable a webhook endpoint.

        Args:
            endpoint_id: The endpoint identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The disabled webhook endpoint.
        """
        return self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/disable",
            cast_to=WebhookEndpointDetailObject,
            timeout=timeout,
        )

    def rotate_endpoint_secret(
        self,
        endpoint_id: str,
        *,
        previous_secret_ttl_seconds: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> RotateWebhookEndpointSecretResponse:
        """Rotate a webhook endpoint's signing secret.

        Args:
            endpoint_id: The endpoint identifier.
            previous_secret_ttl_seconds: Seconds to keep the old secret valid.
            timeout: Override the client-level timeout for this request.

        Returns:
            The new signing secret.
        """
        body: dict[str, Any] = {}
        if previous_secret_ttl_seconds is not None:
            body["previousSecretTtlSeconds"] = previous_secret_ttl_seconds
        return self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/rotate-secret",
            cast_to=RotateWebhookEndpointSecretResponse,
            body=body or None,
            timeout=timeout,
        )

    def set_endpoint_secret(
        self,
        endpoint_id: str,
        *,
        secret: str,
        previous_secret_ttl_seconds: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SetWebhookEndpointSecretResponse:
        """Set a webhook endpoint's signing secret.

        Args:
            endpoint_id: The endpoint identifier.
            secret: The new signing secret.
            previous_secret_ttl_seconds: Seconds to keep the old secret valid.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated secret response.
        """
        body: dict[str, Any] = {"secret": secret}
        if previous_secret_ttl_seconds is not None:
            body["previousSecretTtlSeconds"] = previous_secret_ttl_seconds
        return self._request(
            "PUT",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/secret",
            cast_to=SetWebhookEndpointSecretResponse,
            body=body,
            timeout=timeout,
        )

    @overload
    def create_waiter(
        self,
        endpoint_id: str,
        *,
        body: CreateWebhookWaiterRequest,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWebhookWaiterResponse: ...

    @overload
    def create_waiter(
        self,
        endpoint_id: str,
        *,
        match: dict[str, Any] | None = None,
        filter: str | None = None,
        waiter_timeout: str | None = None,
        tags: str | _List[str] | None = None,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWebhookWaiterResponse: ...

    def create_waiter(
        self,
        endpoint_id: str,
        *,
        body: CreateWebhookWaiterRequest | None = None,
        match: dict[str, Any] | None = None,
        filter: str | None = None,  # noqa: A002
        waiter_timeout: str | None = None,
        tags: str | _List[str] | None = None,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWebhookWaiterResponse:
        """Create a webhook waiter on an endpoint.

        Can be called with a body model or flat keyword arguments:
            create_waiter("ep_id", body=CreateWebhookWaiterRequest(...))
            create_waiter("ep_id", match={"type": "order"}, waiter_timeout="30s")

        The ``waiter_timeout`` kwarg maps to the API's ``timeout`` field.

        Args:
            endpoint_id: The endpoint identifier.
            body: The waiter creation request body.
            match: Match criteria for filtering webhooks.
            filter: Filter expression.
            waiter_timeout: Timeout for the waiter (maps to API ``timeout``).
            tags: Tags to attach.
            idempotency_key: Idempotency key.
            idempotency_key_ttl: TTL for the idempotency key.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_create_waiter_body(
            body,
            match,
            filter,
            waiter_timeout,
            tags,
            idempotency_key,
            idempotency_key_ttl,
        )
        return self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/waiters",
            cast_to=CreateWebhookWaiterResponse,
            body=resolved,
            timeout=timeout,
        )

    def cancel_waiter(
        self,
        waiter_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CancelWebhookWaiterResponse:
        """Cancel a webhook waiter.

        Args:
            waiter_id: The waiter identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The cancellation response.
        """
        return self._request(
            "POST",
            f"/api/v1/webhooks/waiters/{quote(waiter_id)}/cancel",
            cast_to=CancelWebhookWaiterResponse,
            timeout=timeout,
        )

    def list_deliveries(
        self,
        *,
        endpoint: _List[str] | None = None,
        status: _List[str] | None = None,
        period: str | None = None,
        from_date: str | datetime | None = None,
        to_date: str | datetime | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SyncCursorPage[WebhookDeliveryListItem]:
        """List webhook deliveries with optional filters.

        Args:
            endpoint: Filter by endpoint identifier.
            status: Filter by delivery status.
            period: Filter by relative time period.
            from_date: Filter by delivery date lower bound.
            to_date: Filter by delivery date upper bound.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of webhook delivery list items.
        """
        params = _build_deliveries_filter_params(
            endpoint=endpoint,
            status=status,
            period=period,
            from_date=from_date,
            to_date=to_date,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = self._request(
            "GET",
            "/api/v1/webhooks/deliveries",
            cast_to=ListWebhookDeliveriesResult,
            params=params or None,
            timeout=timeout,
        )
        return SyncCursorPage[WebhookDeliveryListItem].from_response(
            data=result.data,
            next_cursor=result.pagination.next,
            previous_cursor=result.pagination.previous,
            make_next=lambda cursor: self.list_deliveries(
                endpoint=endpoint,
                status=status,
                period=period,
                from_date=from_date,
                to_date=to_date,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    def retrieve_delivery(
        self,
        delivery_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WebhookDeliveryObject:
        """Retrieve a webhook delivery by ID.

        Args:
            delivery_id: The delivery identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The webhook delivery object.
        """
        return self._request(
            "GET",
            f"/api/v1/webhooks/deliveries/{quote(delivery_id)}",
            cast_to=WebhookDeliveryObject,
            timeout=timeout,
        )

    def replay_delivery(
        self,
        delivery_id: str,
        *,
        target_id: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ReplayWebhookDeliveryResponse:
        """Replay a webhook delivery.

        Args:
            delivery_id: The delivery identifier.
            target_id: Optional target endpoint to replay to.
            timeout: Override the client-level timeout for this request.

        Returns:
            The replay response.
        """
        params: dict[str, Any] = {}
        if target_id is not None:
            params["targetId"] = target_id
        return self._request(
            "POST",
            f"/api/v1/webhooks/deliveries/{quote(delivery_id)}/replay",
            cast_to=ReplayWebhookDeliveryResponse,
            params=params or None,
            timeout=timeout,
        )


class AsyncWebhooks(AsyncAPIResource):
    """Async methods for managing webhook endpoints, deliveries, and waiters."""

    async def list_endpoints(
        self,
        *,
        webhook: _List[str] | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ListWebhookEndpointsResult:
        """List webhook endpoints.

        Args:
            webhook: Filter by webhook identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The list of webhook endpoints.
        """
        params: dict[str, Any] = {}
        if webhook is not None:
            params["filter[webhook]"] = ",".join(webhook)
        return await self._request(
            "GET",
            "/api/v1/webhooks/endpoints",
            cast_to=ListWebhookEndpointsResult,
            params=params or None,
            timeout=timeout,
        )

    async def retrieve_endpoint(
        self,
        endpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WebhookEndpointDetailObject:
        """Retrieve a webhook endpoint by ID.

        Args:
            endpoint_id: The endpoint identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The webhook endpoint details.
        """
        return await self._request(
            "GET",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}",
            cast_to=WebhookEndpointDetailObject,
            timeout=timeout,
        )

    async def enable_endpoint(
        self,
        endpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WebhookEndpointDetailObject:
        """Enable a webhook endpoint.

        Args:
            endpoint_id: The endpoint identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The enabled webhook endpoint.
        """
        return await self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/enable",
            cast_to=WebhookEndpointDetailObject,
            timeout=timeout,
        )

    async def disable_endpoint(
        self,
        endpoint_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WebhookEndpointDetailObject:
        """Disable a webhook endpoint.

        Args:
            endpoint_id: The endpoint identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The disabled webhook endpoint.
        """
        return await self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/disable",
            cast_to=WebhookEndpointDetailObject,
            timeout=timeout,
        )

    async def rotate_endpoint_secret(
        self,
        endpoint_id: str,
        *,
        previous_secret_ttl_seconds: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> RotateWebhookEndpointSecretResponse:
        """Rotate a webhook endpoint's signing secret.

        Args:
            endpoint_id: The endpoint identifier.
            previous_secret_ttl_seconds: Seconds to keep the old secret valid.
            timeout: Override the client-level timeout for this request.

        Returns:
            The new signing secret.
        """
        body: dict[str, Any] = {}
        if previous_secret_ttl_seconds is not None:
            body["previousSecretTtlSeconds"] = previous_secret_ttl_seconds
        return await self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/rotate-secret",
            cast_to=RotateWebhookEndpointSecretResponse,
            body=body or None,
            timeout=timeout,
        )

    async def set_endpoint_secret(
        self,
        endpoint_id: str,
        *,
        secret: str,
        previous_secret_ttl_seconds: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> SetWebhookEndpointSecretResponse:
        """Set a webhook endpoint's signing secret.

        Args:
            endpoint_id: The endpoint identifier.
            secret: The new signing secret.
            previous_secret_ttl_seconds: Seconds to keep the old secret valid.
            timeout: Override the client-level timeout for this request.

        Returns:
            The updated secret response.
        """
        body: dict[str, Any] = {"secret": secret}
        if previous_secret_ttl_seconds is not None:
            body["previousSecretTtlSeconds"] = previous_secret_ttl_seconds
        return await self._request(
            "PUT",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/secret",
            cast_to=SetWebhookEndpointSecretResponse,
            body=body,
            timeout=timeout,
        )

    @overload
    async def create_waiter(
        self,
        endpoint_id: str,
        *,
        body: CreateWebhookWaiterRequest,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWebhookWaiterResponse: ...

    @overload
    async def create_waiter(
        self,
        endpoint_id: str,
        *,
        match: dict[str, Any] | None = None,
        filter: str | None = None,
        waiter_timeout: str | None = None,
        tags: str | _List[str] | None = None,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWebhookWaiterResponse: ...

    async def create_waiter(
        self,
        endpoint_id: str,
        *,
        body: CreateWebhookWaiterRequest | None = None,
        match: dict[str, Any] | None = None,
        filter: str | None = None,  # noqa: A002
        waiter_timeout: str | None = None,
        tags: str | _List[str] | None = None,
        idempotency_key: str | None = None,
        idempotency_key_ttl: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CreateWebhookWaiterResponse:
        """Create a webhook waiter on an endpoint.

        Can be called with a body model or flat keyword arguments:
            await create_waiter("ep_id", body=CreateWebhookWaiterRequest(...))
            await create_waiter("ep_id", match={"type": "order"}, waiter_timeout="30s")

        The ``waiter_timeout`` kwarg maps to the API's ``timeout`` field.

        Args:
            endpoint_id: The endpoint identifier.
            body: The waiter creation request body.
            match: Match criteria for filtering webhooks.
            filter: Filter expression.
            waiter_timeout: Timeout for the waiter (maps to API ``timeout``).
            tags: Tags to attach.
            idempotency_key: Idempotency key.
            idempotency_key_ttl: TTL for the idempotency key.
            timeout: Override the client-level timeout for this request.
        """
        resolved = _resolve_create_waiter_body(
            body,
            match,
            filter,
            waiter_timeout,
            tags,
            idempotency_key,
            idempotency_key_ttl,
        )
        return await self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{quote(endpoint_id)}/waiters",
            cast_to=CreateWebhookWaiterResponse,
            body=resolved,
            timeout=timeout,
        )

    async def cancel_waiter(
        self,
        waiter_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> CancelWebhookWaiterResponse:
        """Cancel a webhook waiter.

        Args:
            waiter_id: The waiter identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The cancellation response.
        """
        return await self._request(
            "POST",
            f"/api/v1/webhooks/waiters/{quote(waiter_id)}/cancel",
            cast_to=CancelWebhookWaiterResponse,
            timeout=timeout,
        )

    async def list_deliveries(
        self,
        *,
        endpoint: _List[str] | None = None,
        status: _List[str] | None = None,
        period: str | None = None,
        from_date: str | datetime | None = None,
        to_date: str | datetime | None = None,
        page_size: int | None = None,
        cursor_after: str | None = None,
        cursor_before: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> AsyncCursorPage[WebhookDeliveryListItem]:
        """List webhook deliveries with optional filters.

        Args:
            endpoint: Filter by endpoint identifier.
            status: Filter by delivery status.
            period: Filter by relative time period.
            from_date: Filter by delivery date lower bound.
            to_date: Filter by delivery date upper bound.
            page_size: Number of items per page.
            cursor_after: Cursor for the next page.
            cursor_before: Cursor for the previous page.
            timeout: Override the client-level timeout for this request.

        Returns:
            A page of webhook delivery list items.
        """
        params = _build_deliveries_filter_params(
            endpoint=endpoint,
            status=status,
            period=period,
            from_date=from_date,
            to_date=to_date,
            page_size=page_size,
            cursor_after=cursor_after,
            cursor_before=cursor_before,
        )
        result = await self._request(
            "GET",
            "/api/v1/webhooks/deliveries",
            cast_to=ListWebhookDeliveriesResult,
            params=params or None,
            timeout=timeout,
        )
        return AsyncCursorPage[WebhookDeliveryListItem].from_response(
            data=result.data,
            next_cursor=result.pagination.next,
            previous_cursor=result.pagination.previous,
            make_next=lambda cursor: self.list_deliveries(
                endpoint=endpoint,
                status=status,
                period=period,
                from_date=from_date,
                to_date=to_date,
                page_size=page_size,
                cursor_after=cursor,
            ),
        )

    async def retrieve_delivery(
        self,
        delivery_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> WebhookDeliveryObject:
        """Retrieve a webhook delivery by ID.

        Args:
            delivery_id: The delivery identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The webhook delivery object.
        """
        return await self._request(
            "GET",
            f"/api/v1/webhooks/deliveries/{quote(delivery_id)}",
            cast_to=WebhookDeliveryObject,
            timeout=timeout,
        )

    async def replay_delivery(
        self,
        delivery_id: str,
        *,
        target_id: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ReplayWebhookDeliveryResponse:
        """Replay a webhook delivery.

        Args:
            delivery_id: The delivery identifier.
            target_id: Optional target endpoint to replay to.
            timeout: Override the client-level timeout for this request.

        Returns:
            The replay response.
        """
        params: dict[str, Any] = {}
        if target_id is not None:
            params["targetId"] = target_id
        return await self._request(
            "POST",
            f"/api/v1/webhooks/deliveries/{quote(delivery_id)}/replay",
            cast_to=ReplayWebhookDeliveryResponse,
            params=params or None,
            timeout=timeout,
        )
