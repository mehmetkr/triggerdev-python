"""Tests for async Webhooks resource."""

from __future__ import annotations

from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev._pagination import AsyncCursorPage
from triggerdev.types.webhooks import (
    CancelWebhookWaiterResponse,
    CreateWebhookWaiterRequest,
    CreateWebhookWaiterResponse,
    ListWebhookEndpointsResult,
    ReplayWebhookDeliveryResponse,
    RotateWebhookEndpointSecretResponse,
    SetWebhookEndpointSecretResponse,
    WebhookDeliveryObject,
    WebhookEndpointDetailObject,
)

ENDPOINT_JSON: dict[str, Any] = {
    "id": "ep_1234",
    "declaredId": "my-webhook",
    "source": "MANUAL",
    "status": "active",
    "secretProvisioning": "provider",
    "secretSet": True,
    "tenantId": "tenant_1",
    "externalRef": "ref_1",
    "url": "https://example.com/hook",
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:00:00Z",
    "subscribers": [],
    "setupPrompt": "Configure your webhook endpoint",
}

DELIVERY_JSON: dict[str, Any] = {
    "id": "del_1234",
    "endpoint": {"id": "ep_1234", "declaredId": "my-webhook"},
    "status": "succeeded",
    "externalDeliveryId": "ext_del_1",
    "isTest": False,
    "createdAt": "2024-01-01T00:00:00Z",
    "processedAt": "2024-01-01T00:00:01Z",
    "idempotencyKey": "idem_1",
    "event": "test.event",
    "headers": {},
    "rawBodyHash": "abc123",
    "error": None,
    "filterReason": None,
    "targets": [],
    "updatedAt": "2024-01-01T00:00:01Z",
}

SECRET_JSON: dict[str, Any] = {
    "id": "ep_1234",
    "secretSet": True,
    "secret": "whsec_new_secret",
}

SET_SECRET_JSON: dict[str, Any] = {
    "id": "ep_1234",
    "secretSet": True,
}

WAITER_JSON: dict[str, Any] = {
    "id": "waiter_1234",
    "expiresAt": "2024-01-01T01:00:00Z",
    "isCached": False,
}

CANCEL_WAITER_JSON: dict[str, Any] = {
    "cancelled": True,
}

REPLAY_DELIVERY_JSON: dict[str, Any] = {
    "deliveryId": "del_new",
    "replayedFrom": "del_1234",
}


class TestAsyncWebhooksListEndpoints:
    @respx.mock
    async def test_list_endpoints(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/webhooks/endpoints").mock(
            return_value=httpx2.Response(200, json={"data": [ENDPOINT_JSON]})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.list_endpoints()
        assert isinstance(result, ListWebhookEndpointsResult)
        assert route.called


class TestAsyncWebhooksRetrieveEndpoint:
    @respx.mock
    async def test_retrieve_endpoint(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234").mock(
            return_value=httpx2.Response(200, json=ENDPOINT_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.retrieve_endpoint("ep_1234")
        assert isinstance(result, WebhookEndpointDetailObject)
        assert result.id == "ep_1234"


class TestAsyncWebhooksEnableEndpoint:
    @respx.mock
    async def test_enable(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/enable").mock(
            return_value=httpx2.Response(200, json=ENDPOINT_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.enable_endpoint("ep_1234")
        assert isinstance(result, WebhookEndpointDetailObject)


class TestAsyncWebhooksDisableEndpoint:
    @respx.mock
    async def test_disable(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/disable").mock(
            return_value=httpx2.Response(200, json=ENDPOINT_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.disable_endpoint("ep_1234")
        assert isinstance(result, WebhookEndpointDetailObject)


class TestAsyncWebhooksRotateSecret:
    @respx.mock
    async def test_rotate_secret(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/rotate-secret").mock(
            return_value=httpx2.Response(200, json=SECRET_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.rotate_endpoint_secret("ep_1234")
        assert isinstance(result, RotateWebhookEndpointSecretResponse)


class TestAsyncWebhooksSetSecret:
    @respx.mock
    async def test_set_secret(self) -> None:
        respx.put("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/secret").mock(
            return_value=httpx2.Response(200, json=SET_SECRET_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.set_endpoint_secret("ep_1234", secret="my-secret")
        assert isinstance(result, SetWebhookEndpointSecretResponse)


class TestAsyncWebhooksCreateWaiter:
    @respx.mock
    async def test_create_waiter(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/waiters").mock(
            return_value=httpx2.Response(200, json=WAITER_JSON)
        )
        body = CreateWebhookWaiterRequest(timeout="PT30S")
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.create_waiter("ep_1234", body=body)
        assert isinstance(result, CreateWebhookWaiterResponse)
        assert route.called


class TestAsyncWebhooksCancelWaiter:
    @respx.mock
    async def test_cancel_waiter(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/webhooks/waiters/waiter_1234/cancel").mock(
            return_value=httpx2.Response(200, json=CANCEL_WAITER_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.cancel_waiter("waiter_1234")
        assert isinstance(result, CancelWebhookWaiterResponse)


class TestAsyncWebhooksListDeliveries:
    @respx.mock
    async def test_list_deliveries(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/webhooks/deliveries").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [DELIVERY_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.list_deliveries()
        assert isinstance(result, AsyncCursorPage)
        assert route.called


class TestAsyncWebhooksRetrieveDelivery:
    @respx.mock
    async def test_retrieve_delivery(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/webhooks/deliveries/del_1234").mock(
            return_value=httpx2.Response(200, json=DELIVERY_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.retrieve_delivery("del_1234")
        assert isinstance(result, WebhookDeliveryObject)
        assert result.id == "del_1234"


class TestAsyncWebhooksReplayDelivery:
    @respx.mock
    async def test_replay_delivery(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/webhooks/deliveries/del_1234/replay").mock(
            return_value=httpx2.Response(200, json=REPLAY_DELIVERY_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.webhooks.replay_delivery("del_1234")
        assert isinstance(result, ReplayWebhookDeliveryResponse)
        assert route.called
