"""Tests for webhook and waitpoint Pydantic models.

Verifies JSON roundtrip, alias resolution, required vs optional,
allOf inheritance, nullable handling, and Literal enums.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from triggerdev.types.waitpoints import (
    CompleteWaitpointTokenRequest,
    CompleteWaitpointTokenResponse,
    CreateWaitpointTokenRequest,
    CreateWaitpointTokenResponse,
    ListWaitpointTokensResult,
    WaitpointTokenObject,
    WaitpointTokenStatus,
)
from triggerdev.types.webhooks import (
    CancelWebhookWaiterResponse,
    CreateWebhookWaiterRequest,
    CreateWebhookWaiterResponse,
    ListWebhookDeliveriesResult,
    ListWebhookEndpointsResult,
    ReplayWebhookDeliveryResponse,
    RotateWebhookEndpointSecretResponse,
    SetWebhookEndpointSecretResponse,
    WebhookDeliveryEndpoint,
    WebhookDeliveryListItem,
    WebhookDeliveryObject,
    WebhookDeliveryTarget,
    WebhookDeliveryTargetWaiters,
    WebhookEndpointDetailObject,
    WebhookEndpointObject,
    WebhookEndpointSubscriber,
    WebhookWaiterErrorResponse,
)


class TestWaitpointModels:
    def test_waitpoint_token_object_full(self) -> None:
        data = {
            "id": "waitpoint_abc123",
            "url": "https://api.trigger.dev/api/v1/waitpoints/tokens/waitpoint_abc123/callback/abc123hash",
            "status": "WAITING",
            "tags": ["user:1234"],
            "createdAt": "2026-01-01T00:00:00Z",
            "idempotencyKey": "approval-user-1234",
            "idempotencyKeyExpiresAt": "2026-01-02T00:00:00Z",
            "timeoutAt": "2026-01-01T01:00:00Z",
            "completedAt": None,
            "output": None,
            "outputType": None,
            "outputIsError": None,
        }
        obj = WaitpointTokenObject.model_validate(data)
        assert obj.status == "WAITING"
        assert obj.idempotency_key == "approval-user-1234"
        assert obj.completed_at is None

    def test_waitpoint_status_literal(self) -> None:
        assert "TIMED_OUT" in WaitpointTokenStatus.__args__

    def test_create_waitpoint_token_request(self) -> None:
        data = {
            "idempotencyKey": "approval-user-1234",
            "idempotencyKeyTTL": "1h",
            "timeout": "1h",
            "tags": ["user:1234"],
        }
        obj = CreateWaitpointTokenRequest.model_validate(data)
        assert obj.idempotency_key_ttl == "1h"

    def test_create_waitpoint_tags_as_string(self) -> None:
        data = {"tags": "single-tag"}
        obj = CreateWaitpointTokenRequest.model_validate(data)
        assert obj.tags == "single-tag"

    def test_create_waitpoint_tags_as_list(self) -> None:
        data = {"tags": ["tag1", "tag2"]}
        obj = CreateWaitpointTokenRequest.model_validate(data)
        assert obj.tags == ["tag1", "tag2"]

    def test_create_waitpoint_token_response(self) -> None:
        data = {
            "id": "waitpoint_abc",
            "isCached": False,
            "url": "https://example.com/callback",
        }
        obj = CreateWaitpointTokenResponse.model_validate(data)
        assert obj.is_cached is False

    def test_complete_waitpoint_token_request(self) -> None:
        data = {"data": {"status": "approved"}}
        obj = CompleteWaitpointTokenRequest.model_validate(data)
        assert obj.data == {"status": "approved"}
        empty = CompleteWaitpointTokenRequest.model_validate({})
        assert empty.data is None

    def test_complete_waitpoint_token_response(self) -> None:
        obj = CompleteWaitpointTokenResponse.model_validate({"success": True})
        assert obj.success is True

    def test_list_waitpoint_tokens_result(self) -> None:
        data = {
            "data": [
                {
                    "id": "waitpoint_1",
                    "url": "https://example.com",
                    "status": "COMPLETED",
                    "tags": [],
                    "createdAt": "2026-01-01T00:00:00Z",
                }
            ],
            "pagination": {"next": "waitpoint_2", "previous": None},
        }
        obj = ListWaitpointTokensResult.model_validate(data)
        assert len(obj.data) == 1
        assert obj.pagination.next == "waitpoint_2"


class TestWebhookModels:
    def test_webhook_endpoint_object(self) -> None:
        data = {
            "id": "wh_cm1a2b3c4d5e6f",
            "declaredId": "stripe",
            "source": "stripe",
            "status": "active",
            "secretProvisioning": "provider",
            "secretSet": True,
            "tenantId": None,
            "externalRef": None,
            "url": "https://api.trigger.dev/webhooks/v1/ingest/abc",
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T00:00:00Z",
        }
        obj = WebhookEndpointObject.model_validate(data)
        assert obj.declared_id == "stripe"
        assert obj.secret_provisioning == "provider"
        assert obj.tenant_id is None

    def test_webhook_endpoint_detail_inherits(self) -> None:
        data = {
            "id": "wh_1",
            "declaredId": "stripe",
            "source": "stripe",
            "status": "active",
            "secretProvisioning": "provider",
            "secretSet": True,
            "tenantId": None,
            "externalRef": None,
            "url": "https://example.com",
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T00:00:00Z",
            "subscribers": [
                {
                    "id": "process-checkout",
                    "type": "task",
                    "taskId": "process-checkout",
                    "filter": "event.type == 'checkout.session.completed'",
                }
            ],
            "setupPrompt": "Register the endpoint with Stripe.",
        }
        obj = WebhookEndpointDetailObject.model_validate(data)
        assert isinstance(obj, WebhookEndpointObject)
        assert len(obj.subscribers) == 1
        assert isinstance(obj.subscribers[0], WebhookEndpointSubscriber)
        assert obj.setup_prompt == "Register the endpoint with Stripe."

    def test_webhook_delivery_list_item(self) -> None:
        data = {
            "id": "whd_1234",
            "endpoint": {"id": "wh_1", "declaredId": "stripe"},
            "status": "succeeded",
            "externalDeliveryId": "evt_123",
            "isTest": False,
            "createdAt": "2026-01-01T00:00:00Z",
            "processedAt": "2026-01-01T00:00:01Z",
        }
        obj = WebhookDeliveryListItem.model_validate(data)
        assert isinstance(obj.endpoint, WebhookDeliveryEndpoint)
        assert obj.endpoint.declared_id == "stripe"

    def test_webhook_delivery_null_endpoint(self) -> None:
        data = {
            "id": "whd_1234",
            "endpoint": None,
            "status": "failed",
            "externalDeliveryId": "evt_123",
            "isTest": False,
            "createdAt": "2026-01-01T00:00:00Z",
            "processedAt": None,
        }
        obj = WebhookDeliveryListItem.model_validate(data)
        assert obj.endpoint is None
        assert obj.processed_at is None

    def test_webhook_delivery_object_inherits(self) -> None:
        data = {
            "id": "whd_1234",
            "endpoint": {"id": "wh_1", "declaredId": "stripe"},
            "status": "succeeded",
            "externalDeliveryId": "evt_123",
            "isTest": False,
            "createdAt": "2026-01-01T00:00:00Z",
            "processedAt": "2026-01-01T00:00:01Z",
            "idempotencyKey": "key_1",
            "event": {"type": "checkout.session.completed"},
            "headers": {"content-type": "application/json"},
            "rawBodyHash": "sha256:abc",
            "error": None,
            "filterReason": None,
            "targets": [
                {
                    "id": "process-checkout",
                    "type": "task",
                    "status": "succeeded",
                    "reason": None,
                    "error": None,
                    "runId": "run_1",
                    "sessionId": None,
                    "waiters": None,
                }
            ],
            "updatedAt": "2026-01-01T00:00:01Z",
        }
        obj = WebhookDeliveryObject.model_validate(data)
        assert isinstance(obj, WebhookDeliveryListItem)
        assert obj.idempotency_key == "key_1"
        assert len(obj.targets) == 1
        assert isinstance(obj.targets[0], WebhookDeliveryTarget)

    def test_webhook_delivery_target_with_waiters(self) -> None:
        data = {
            "id": "waiters",
            "type": "waiter",
            "status": "succeeded",
            "reason": None,
            "error": None,
            "runId": None,
            "sessionId": None,
            "waiters": {"matched": 3, "resumed": 2, "failed": 1},
        }
        obj = WebhookDeliveryTarget.model_validate(data)
        assert isinstance(obj.waiters, WebhookDeliveryTargetWaiters)
        assert obj.waiters.matched == 3

    def test_rotate_secret_response(self) -> None:
        data = {
            "id": "wh_1",
            "secretSet": True,
            "secret": "whsec_new",
            "previousSecretExpiresAt": "2026-01-02T00:00:00Z",
        }
        obj = RotateWebhookEndpointSecretResponse.model_validate(data)
        assert obj.secret == "whsec_new"
        assert obj.previous_secret_expires_at is not None

    def test_set_secret_response(self) -> None:
        data = {"id": "wh_1", "secretSet": True}
        obj = SetWebhookEndpointSecretResponse.model_validate(data)
        assert obj.secret_set is True
        assert obj.previous_secret_expires_at is None

    def test_create_webhook_waiter_request(self) -> None:
        data = {
            "match": {"event.type": "payment_intent.succeeded"},
            "filter": "event.data.object.amount > 1000",
            "timeout": "1h",
            "tags": ["user:1234"],
            "idempotencyKey": "key_1",
            "idempotencyKeyTTL": "1h",
        }
        obj = CreateWebhookWaiterRequest.model_validate(data)
        assert obj.match == {"event.type": "payment_intent.succeeded"}

    def test_create_webhook_waiter_response(self) -> None:
        data = {
            "id": "waitpoint_abc",
            "expiresAt": "2026-01-02T00:00:00Z",
            "isCached": False,
            "url": "https://example.com/webhook",
        }
        obj = CreateWebhookWaiterResponse.model_validate(data)
        assert obj.is_cached is False
        assert obj.url == "https://example.com/webhook"

    def test_webhook_waiter_error_response(self) -> None:
        data = {
            "error": "Limit reached",
            "code": "webhook_waiter_limit",
            "reason": "environment_limit",
        }
        obj = WebhookWaiterErrorResponse.model_validate(data)
        assert obj.code == "webhook_waiter_limit"
        assert obj.reason == "environment_limit"

    def test_cancel_webhook_waiter_response(self) -> None:
        data = {"cancelled": False, "reason": "too_late", "deliveryId": "whd_1234"}
        obj = CancelWebhookWaiterResponse.model_validate(data)
        assert obj.cancelled is False
        assert obj.delivery_id == "whd_1234"

    def test_replay_delivery_response(self) -> None:
        data = {"deliveryId": "whd_5678", "replayedFrom": "whd_1234"}
        obj = ReplayWebhookDeliveryResponse.model_validate(data)
        assert obj.delivery_id == "whd_5678"

    def test_list_webhook_endpoints_no_pagination(self) -> None:
        data = {"data": []}
        obj = ListWebhookEndpointsResult.model_validate(data)
        assert obj.data == []

    def test_subscriber_null_filter_accepted(self) -> None:
        data = {
            "id": "process-checkout",
            "type": "task",
            "taskId": "process-checkout",
            "filter": None,
        }
        obj = WebhookEndpointSubscriber.model_validate(data)
        assert obj.filter is None

    def test_subscriber_missing_filter_rejected(self) -> None:
        data = {"id": "sub", "type": "task", "taskId": "sub"}
        with pytest.raises(ValidationError):
            WebhookEndpointSubscriber.model_validate(data)

    def test_delivery_object_requires_event_headers_error(self) -> None:
        base = {
            "id": "whd_1",
            "endpoint": None,
            "status": "failed",
            "externalDeliveryId": "evt_1",
            "isTest": False,
            "createdAt": "2026-01-01T00:00:00Z",
            "processedAt": None,
            "idempotencyKey": "k1",
            "rawBodyHash": None,
            "filterReason": None,
            "targets": [],
            "updatedAt": "2026-01-01T00:00:00Z",
        }
        with pytest.raises(ValidationError):
            WebhookDeliveryObject.model_validate(base)

        base["event"] = {}
        base["headers"] = None
        base["error"] = None
        obj = WebhookDeliveryObject.model_validate(base)
        assert obj.event == {}
        assert obj.headers is None
        assert obj.error is None

    def test_list_webhook_deliveries_with_pagination(self) -> None:
        data = {
            "data": [],
            "pagination": {"next": "whd_old", "previous": "whd_new"},
        }
        obj = ListWebhookDeliveriesResult.model_validate(data)
        assert obj.pagination.next == "whd_old"
