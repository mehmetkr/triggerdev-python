"""Tests for the Webhooks resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import httpx2
import pytest
import respx

from triggerdev._pagination import SyncCursorPage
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

if TYPE_CHECKING:
    from triggerdev import Client

ENDPOINT_JSON = {
    "id": "ep_1234",
    "declaredId": "my-webhook",
    "source": "MANUAL",
    "status": "active",
    "secretProvisioning": "provider",
    "secretSet": True,
    "tenantId": "tenant_1",
    "externalRef": "ext_ref_1",
    "url": "https://example.com/hook",
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:00:00Z",
    "subscribers": [],
    "setupPrompt": "",
}

DELIVERY_JSON = {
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


class TestWebhooksListEndpoints:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/webhooks/endpoints").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [ENDPOINT_JSON]},
            )
        )
        result = client.webhooks.list_endpoints()
        assert isinstance(result, ListWebhookEndpointsResult)
        assert route.called

    @respx.mock
    def test_list_with_webhook_filter(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/webhooks/endpoints").mock(
            return_value=httpx2.Response(200, json={"data": []})
        )
        client.webhooks.list_endpoints(webhook=["my-webhook"])
        url = str(route.calls[0].request.url)
        assert "filter%5Bwebhook%5D" in url or "filter[webhook]" in url


class TestWebhooksRetrieveEndpoint:
    @respx.mock
    def test_retrieve(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234").mock(
            return_value=httpx2.Response(200, json=ENDPOINT_JSON)
        )
        result = client.webhooks.retrieve_endpoint("ep_1234")
        assert isinstance(result, WebhookEndpointDetailObject)
        assert result.id == "ep_1234"


class TestWebhooksEnableEndpoint:
    @respx.mock
    def test_enable(self, client: Client) -> None:
        respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/enable").mock(
            return_value=httpx2.Response(200, json={**ENDPOINT_JSON, "active": True})
        )
        result = client.webhooks.enable_endpoint("ep_1234")
        assert isinstance(result, WebhookEndpointDetailObject)


class TestWebhooksDisableEndpoint:
    @respx.mock
    def test_disable(self, client: Client) -> None:
        respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/disable").mock(
            return_value=httpx2.Response(200, json={**ENDPOINT_JSON, "active": False})
        )
        result = client.webhooks.disable_endpoint("ep_1234")
        assert isinstance(result, WebhookEndpointDetailObject)


class TestWebhooksRotateSecret:
    @respx.mock
    def test_rotate_basic(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/rotate-secret").mock(
            return_value=httpx2.Response(200, json={"id": "ep_1234", "secretSet": True, "secret": "whsec_new"})
        )
        result = client.webhooks.rotate_endpoint_secret("ep_1234")
        assert isinstance(result, RotateWebhookEndpointSecretResponse)
        assert route.called

    @respx.mock
    def test_rotate_with_ttl(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/rotate-secret").mock(
            return_value=httpx2.Response(200, json={"id": "ep_1234", "secretSet": True, "secret": "whsec_new"})
        )
        client.webhooks.rotate_endpoint_secret("ep_1234", previous_secret_ttl_seconds=3600)
        sent = json.loads(route.calls[0].request.read())
        assert sent["previousSecretTtlSeconds"] == 3600


class TestWebhooksSetSecret:
    @respx.mock
    def test_set_secret(self, client: Client) -> None:
        route = respx.put("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/secret").mock(
            return_value=httpx2.Response(200, json={"id": "ep_1234", "secretSet": True})
        )
        result = client.webhooks.set_endpoint_secret("ep_1234", secret="whsec_custom")
        assert isinstance(result, SetWebhookEndpointSecretResponse)
        sent = json.loads(route.calls[0].request.read())
        assert sent["secret"] == "whsec_custom"


class TestWebhooksCreateWaiter:
    @respx.mock
    def test_create_waiter(self, client: Client) -> None:
        waiter_json = {"id": "waiter_1234", "expiresAt": "2024-01-02T00:00:00Z", "isCached": False}
        route = respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/waiters").mock(
            return_value=httpx2.Response(200, json=waiter_json)
        )
        body = CreateWebhookWaiterRequest(timeout="PT30S")
        result = client.webhooks.create_waiter("ep_1234", body=body)
        assert isinstance(result, CreateWebhookWaiterResponse)
        sent = json.loads(route.calls[0].request.read())
        assert sent["timeout"] == "PT30S"
        assert route.called


class TestWebhooksCreateWaiterFlatKwargs:
    @respx.mock
    def test_flat_kwargs_sends_correct_body(self, client: Client) -> None:
        waiter_json = {"id": "waiter_1234", "expiresAt": "2024-01-02T00:00:00Z", "isCached": False}
        route = respx.post("https://api.trigger.dev/api/v1/webhooks/endpoints/ep_1234/waiters").mock(
            return_value=httpx2.Response(200, json=waiter_json)
        )
        result = client.webhooks.create_waiter(
            "ep_1234",
            waiter_timeout="PT60S",
            match={"event": "push"},
            idempotency_key="idem-1",
        )
        assert isinstance(result, CreateWebhookWaiterResponse)
        sent = json.loads(route.calls[0].request.content)
        assert sent["timeout"] == "PT60S"
        assert sent["match"] == {"event": "push"}
        assert sent["idempotencyKey"] == "idem-1"

    def test_body_and_kwargs_raises_value_error(self, client: Client) -> None:
        with pytest.raises(ValueError, match="Cannot pass both"):
            client.webhooks.create_waiter(
                "ep_1234",
                body=CreateWebhookWaiterRequest(timeout="PT30S"),
                waiter_timeout="PT60S",
            )


class TestWebhooksCancelWaiter:
    @respx.mock
    def test_cancel_waiter(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/webhooks/waiters/waiter_1234/cancel").mock(
            return_value=httpx2.Response(200, json={"cancelled": True})
        )
        result = client.webhooks.cancel_waiter("waiter_1234")
        assert isinstance(result, CancelWebhookWaiterResponse)
        assert route.called


class TestWebhooksListDeliveries:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/webhooks/deliveries").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [DELIVERY_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        result = client.webhooks.list_deliveries()
        assert isinstance(result, SyncCursorPage)
        assert route.called

    @respx.mock
    def test_list_with_filters(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/webhooks/deliveries").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        client.webhooks.list_deliveries(
            endpoint=["ep_1234"],
            status=["SUCCESS"],
            page_size=10,
        )
        url = str(route.calls[0].request.url)
        assert "filter%5Bendpoint%5D" in url or "filter[endpoint]" in url
        assert "filter%5Bstatus%5D" in url or "filter[status]" in url
        assert "page%5Bsize%5D" in url or "page[size]" in url


class TestWebhooksRetrieveDelivery:
    @respx.mock
    def test_retrieve(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/webhooks/deliveries/del_1234").mock(
            return_value=httpx2.Response(200, json=DELIVERY_JSON)
        )
        result = client.webhooks.retrieve_delivery("del_1234")
        assert isinstance(result, WebhookDeliveryObject)
        assert result.id == "del_1234"


class TestWebhooksReplayDelivery:
    @respx.mock
    def test_replay_basic(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/webhooks/deliveries/del_1234/replay").mock(
            return_value=httpx2.Response(200, json={"deliveryId": "del_new", "replayedFrom": "del_1234"})
        )
        result = client.webhooks.replay_delivery("del_1234")
        assert isinstance(result, ReplayWebhookDeliveryResponse)
        assert route.called

    @respx.mock
    def test_replay_with_target(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/webhooks/deliveries/del_1234/replay").mock(
            return_value=httpx2.Response(200, json={"deliveryId": "del_new", "replayedFrom": "del_1234"})
        )
        client.webhooks.replay_delivery("del_1234", target_id="ep_5678")
        url = str(route.calls[0].request.url)
        assert "targetId=ep_5678" in url
