"""Webhooks resource client."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._pagination import AsyncCursorPage, SyncCursorPage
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


class Webhooks(SyncAPIResource):
    """Methods for managing webhook endpoints, deliveries, and waiters."""

    def list_endpoints(
        self,
        *,
        webhook: _List[str] | None = None,
    ) -> ListWebhookEndpointsResult:
        params: dict[str, Any] = {}
        if webhook is not None:
            params["filter[webhook]"] = ",".join(webhook)
        return self._request(
            "GET",
            "/api/v1/webhooks/endpoints",
            cast_to=ListWebhookEndpointsResult,
            params=params or None,
        )

    def retrieve_endpoint(self, endpoint_id: str) -> WebhookEndpointDetailObject:
        return self._request(
            "GET",
            f"/api/v1/webhooks/endpoints/{endpoint_id}",
            cast_to=WebhookEndpointDetailObject,
        )

    def enable_endpoint(self, endpoint_id: str) -> WebhookEndpointDetailObject:
        return self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/enable",
            cast_to=WebhookEndpointDetailObject,
        )

    def disable_endpoint(self, endpoint_id: str) -> WebhookEndpointDetailObject:
        return self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/disable",
            cast_to=WebhookEndpointDetailObject,
        )

    def rotate_endpoint_secret(
        self,
        endpoint_id: str,
        *,
        previous_secret_ttl_seconds: int | None = None,
    ) -> RotateWebhookEndpointSecretResponse:
        body: dict[str, Any] = {}
        if previous_secret_ttl_seconds is not None:
            body["previousSecretTtlSeconds"] = previous_secret_ttl_seconds
        return self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/rotate-secret",
            cast_to=RotateWebhookEndpointSecretResponse,
            body=body or None,
        )

    def set_endpoint_secret(
        self,
        endpoint_id: str,
        *,
        secret: str,
        previous_secret_ttl_seconds: int | None = None,
    ) -> SetWebhookEndpointSecretResponse:
        body: dict[str, Any] = {"secret": secret}
        if previous_secret_ttl_seconds is not None:
            body["previousSecretTtlSeconds"] = previous_secret_ttl_seconds
        return self._request(
            "PUT",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/secret",
            cast_to=SetWebhookEndpointSecretResponse,
            body=body,
        )

    def create_waiter(
        self,
        endpoint_id: str,
        *,
        body: CreateWebhookWaiterRequest,
    ) -> CreateWebhookWaiterResponse:
        return self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/waiters",
            cast_to=CreateWebhookWaiterResponse,
            body=body.model_dump(by_alias=True, exclude_none=True),
        )

    def cancel_waiter(self, waiter_id: str) -> CancelWebhookWaiterResponse:
        return self._request(
            "POST",
            f"/api/v1/webhooks/waiters/{waiter_id}/cancel",
            cast_to=CancelWebhookWaiterResponse,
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
    ) -> SyncCursorPage[WebhookDeliveryListItem]:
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
        )
        next_cursor = result.pagination.next
        prev_cursor = result.pagination.previous

        def fetch_next() -> SyncCursorPage[WebhookDeliveryListItem]:
            return self.list_deliveries(
                endpoint=endpoint,
                status=status,
                period=period,
                from_date=from_date,
                to_date=to_date,
                page_size=page_size,
                cursor_after=next_cursor,
            )

        return SyncCursorPage(
            data=result.data,
            next_cursor=next_cursor,
            previous_cursor=prev_cursor,
            fetch_next=fetch_next if next_cursor else None,
        )

    def retrieve_delivery(self, delivery_id: str) -> WebhookDeliveryObject:
        return self._request(
            "GET",
            f"/api/v1/webhooks/deliveries/{delivery_id}",
            cast_to=WebhookDeliveryObject,
        )

    def replay_delivery(
        self,
        delivery_id: str,
        *,
        target_id: str | None = None,
    ) -> ReplayWebhookDeliveryResponse:
        params: dict[str, Any] = {}
        if target_id is not None:
            params["targetId"] = target_id
        return self._request(
            "POST",
            f"/api/v1/webhooks/deliveries/{delivery_id}/replay",
            cast_to=ReplayWebhookDeliveryResponse,
            params=params or None,
        )


class AsyncWebhooks(AsyncAPIResource):
    """Async methods for managing webhook endpoints, deliveries, and waiters."""

    async def list_endpoints(
        self,
        *,
        webhook: _List[str] | None = None,
    ) -> ListWebhookEndpointsResult:
        params: dict[str, Any] = {}
        if webhook is not None:
            params["filter[webhook]"] = ",".join(webhook)
        return await self._request(
            "GET",
            "/api/v1/webhooks/endpoints",
            cast_to=ListWebhookEndpointsResult,
            params=params or None,
        )

    async def retrieve_endpoint(self, endpoint_id: str) -> WebhookEndpointDetailObject:
        return await self._request(
            "GET",
            f"/api/v1/webhooks/endpoints/{endpoint_id}",
            cast_to=WebhookEndpointDetailObject,
        )

    async def enable_endpoint(self, endpoint_id: str) -> WebhookEndpointDetailObject:
        return await self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/enable",
            cast_to=WebhookEndpointDetailObject,
        )

    async def disable_endpoint(self, endpoint_id: str) -> WebhookEndpointDetailObject:
        return await self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/disable",
            cast_to=WebhookEndpointDetailObject,
        )

    async def rotate_endpoint_secret(
        self,
        endpoint_id: str,
        *,
        previous_secret_ttl_seconds: int | None = None,
    ) -> RotateWebhookEndpointSecretResponse:
        body: dict[str, Any] = {}
        if previous_secret_ttl_seconds is not None:
            body["previousSecretTtlSeconds"] = previous_secret_ttl_seconds
        return await self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/rotate-secret",
            cast_to=RotateWebhookEndpointSecretResponse,
            body=body or None,
        )

    async def set_endpoint_secret(
        self,
        endpoint_id: str,
        *,
        secret: str,
        previous_secret_ttl_seconds: int | None = None,
    ) -> SetWebhookEndpointSecretResponse:
        body: dict[str, Any] = {"secret": secret}
        if previous_secret_ttl_seconds is not None:
            body["previousSecretTtlSeconds"] = previous_secret_ttl_seconds
        return await self._request(
            "PUT",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/secret",
            cast_to=SetWebhookEndpointSecretResponse,
            body=body,
        )

    async def create_waiter(
        self,
        endpoint_id: str,
        *,
        body: CreateWebhookWaiterRequest,
    ) -> CreateWebhookWaiterResponse:
        return await self._request(
            "POST",
            f"/api/v1/webhooks/endpoints/{endpoint_id}/waiters",
            cast_to=CreateWebhookWaiterResponse,
            body=body.model_dump(by_alias=True, exclude_none=True),
        )

    async def cancel_waiter(self, waiter_id: str) -> CancelWebhookWaiterResponse:
        return await self._request(
            "POST",
            f"/api/v1/webhooks/waiters/{waiter_id}/cancel",
            cast_to=CancelWebhookWaiterResponse,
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
    ) -> AsyncCursorPage[WebhookDeliveryListItem]:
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
        )
        next_cursor = result.pagination.next
        prev_cursor = result.pagination.previous

        async def fetch_next() -> AsyncCursorPage[WebhookDeliveryListItem]:
            return await self.list_deliveries(
                endpoint=endpoint,
                status=status,
                period=period,
                from_date=from_date,
                to_date=to_date,
                page_size=page_size,
                cursor_after=next_cursor,
            )

        return AsyncCursorPage(
            data=result.data,
            next_cursor=next_cursor,
            previous_cursor=prev_cursor,
            fetch_next=fetch_next if next_cursor else None,
        )

    async def retrieve_delivery(self, delivery_id: str) -> WebhookDeliveryObject:
        return await self._request(
            "GET",
            f"/api/v1/webhooks/deliveries/{delivery_id}",
            cast_to=WebhookDeliveryObject,
        )

    async def replay_delivery(
        self,
        delivery_id: str,
        *,
        target_id: str | None = None,
    ) -> ReplayWebhookDeliveryResponse:
        params: dict[str, Any] = {}
        if target_id is not None:
            params["targetId"] = target_id
        return await self._request(
            "POST",
            f"/api/v1/webhooks/deliveries/{delivery_id}/replay",
            cast_to=ReplayWebhookDeliveryResponse,
            params=params or None,
        )
