"""Tests for Tier 2 Pydantic models.

Covers all 6 Tier 2 modules: sessions, batches, waitpoints,
webhooks, bulk_actions, errors. Verifies JSON roundtrip,
alias resolution, required vs optional, allOf inheritance,
oneOf union, nullable handling, and Literal enums.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from triggerdev.types.batches import (
    BatchErrorItem,
    BatchObject,
    BatchResultItem,
    BatchResultsResponse,
    BatchResultUsage,
    BatchStatus,
)
from triggerdev.types.bulk_actions import (
    AbortBulkActionResponse,
    BulkActionCounts,
    BulkActionFilter,
    BulkActionObject,
    CancelByFilterBody,
    CancelByRunIdsBody,
    CreateBulkActionRequestBody,
    CreateBulkActionResponse,
    ListBulkActionsResult,
    ReplayByFilterBody,
    ReplayByRunIdsBody,
)
from triggerdev.types.errors import (
    ErrorListItem,
    ErrorObject,
    ErrorObjectStatus,
    IgnoreErrorBody,
    ListErrorsResult,
    ResolveErrorBody,
)
from triggerdev.types.sessions import (
    CloseSessionRequestBody,
    CreatedSessionResponseBody,
    CreateSessionRequestBody,
    ListSessionsResult,
    SessionObject,
    SessionsPagination,
    SessionTriggerConfig,
    UpdateSessionRequestBody,
)
from triggerdev.types.shared import QueueType, QueueTypeName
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


class TestSharedAdditions:
    def test_queue_type_name_roundtrip(self) -> None:
        data = {"type": "task", "name": "my-queue"}
        obj = QueueTypeName.model_validate(data)
        assert obj.type == "task"
        assert obj.name == "my-queue"
        assert obj.model_dump(by_alias=True) == data

    def test_queue_type_literal(self) -> None:
        assert QueueType.__args__ == ("task", "custom")


class TestSessionModels:
    def test_session_trigger_config_roundtrip(self) -> None:
        data = {
            "basePayload": {"chatId": "chat_1"},
            "machine": "small-1x",
            "queue": "my-queue",
            "tags": ["env:prod"],
            "maxAttempts": 3,
            "maxDuration": 600,
            "lockToVersion": "20240523.1",
            "region": "us-east-1",
            "idleTimeoutInSeconds": 300,
        }
        obj = SessionTriggerConfig.model_validate(data)
        assert obj.base_payload == {"chatId": "chat_1"}
        assert obj.max_attempts == 3
        assert obj.idle_timeout_in_seconds == 300
        dumped = obj.model_dump(by_alias=True, exclude_none=True)
        assert dumped == data

    def test_session_object_required_fields(self) -> None:
        data = {
            "id": "session_abc123",
            "type": "chat.agent",
            "taskIdentifier": "my-chat",
            "tags": ["chat:1234"],
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T00:00:00Z",
        }
        obj = SessionObject.model_validate(data)
        assert obj.id == "session_abc123"
        assert obj.external_id is None
        assert obj.metadata is None
        assert obj.closed_at is None

    def test_session_object_nullable_fields(self) -> None:
        data = {
            "id": "session_1",
            "type": "chat.agent",
            "taskIdentifier": "my-chat",
            "tags": [],
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T00:00:00Z",
            "externalId": None,
            "currentRunId": None,
            "metadata": None,
            "closedAt": None,
            "closedReason": None,
            "expiresAt": None,
        }
        obj = SessionObject.model_validate(data)
        assert obj.external_id is None
        assert obj.current_run_id is None

    def test_create_session_request_body(self) -> None:
        data = {
            "type": "chat.agent",
            "taskIdentifier": "my-chat",
            "triggerConfig": {"basePayload": {}},
            "externalId": "chat_1234",
            "tags": ["env:prod"],
            "metadata": {"key": "value"},
            "expiresAt": "2026-12-31T23:59:59Z",
        }
        obj = CreateSessionRequestBody.model_validate(data)
        assert obj.task_identifier == "my-chat"
        assert obj.external_id == "chat_1234"
        assert isinstance(obj.trigger_config, SessionTriggerConfig)

    def test_created_session_response_inherits_session(self) -> None:
        data = {
            "id": "session_abc123",
            "type": "chat.agent",
            "taskIdentifier": "my-chat",
            "tags": [],
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T00:00:00Z",
            "runId": "run_def456",
            "publicAccessToken": "tok_xyz",
            "isCached": False,
        }
        obj = CreatedSessionResponseBody.model_validate(data)
        assert isinstance(obj, SessionObject)
        assert obj.run_id == "run_def456"
        assert obj.public_access_token == "tok_xyz"
        assert obj.is_cached is False
        assert obj.id == "session_abc123"

    def test_update_session_all_optional(self) -> None:
        obj = UpdateSessionRequestBody.model_validate({})
        assert obj.tags is None
        assert obj.metadata is None
        assert obj.external_id is None

    def test_close_session_body(self) -> None:
        obj = CloseSessionRequestBody.model_validate({"reason": "user signed out"})
        assert obj.reason == "user signed out"
        empty = CloseSessionRequestBody.model_validate({})
        assert empty.reason is None

    def test_sessions_pagination(self) -> None:
        data = {"next": "session_abc", "previous": "session_xyz"}
        obj = SessionsPagination.model_validate(data)
        assert obj.next == "session_abc"

    def test_list_sessions_result(self) -> None:
        data = {
            "data": [
                {
                    "id": "session_1",
                    "type": "chat.agent",
                    "taskIdentifier": "my-chat",
                    "tags": [],
                    "createdAt": "2026-01-01T00:00:00Z",
                    "updatedAt": "2026-01-01T00:00:00Z",
                }
            ],
            "pagination": {"next": "session_2"},
        }
        obj = ListSessionsResult.model_validate(data)
        assert len(obj.data) == 1
        assert isinstance(obj.data[0], SessionObject)


class TestBatchModels:
    def test_batch_object_roundtrip(self) -> None:
        data = {
            "id": "batch_123",
            "status": "COMPLETED",
            "idempotencyKey": None,
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T12:00:00Z",
            "runCount": 5,
            "runs": ["run_1", "run_2"],
            "successfulRunCount": 4,
            "failedRunCount": 1,
            "errors": None,
        }
        obj = BatchObject.model_validate(data)
        assert obj.status == "COMPLETED"
        assert obj.run_count == 5
        assert obj.successful_run_count == 4

    def test_batch_status_literal(self) -> None:
        assert "PENDING" in BatchStatus.__args__
        assert "PARTIAL_FAILED" in BatchStatus.__args__

    def test_batch_result_item(self) -> None:
        data = {
            "ok": True,
            "id": "run_1",
            "output": '{"result": 42}',
            "outputType": "application/json",
            "taskIdentifier": "my-task",
            "usage": {"durationMs": 1500.0},
        }
        obj = BatchResultItem.model_validate(data)
        assert obj.ok is True
        assert isinstance(obj.usage, BatchResultUsage)
        assert obj.usage.duration_ms == 1500.0

    def test_batch_result_item_error(self) -> None:
        data = {
            "ok": False,
            "id": "run_2",
            "error": {"message": "failed"},
            "taskIdentifier": "my-task",
        }
        obj = BatchResultItem.model_validate(data)
        assert obj.ok is False
        assert obj.error == {"message": "failed"}
        assert obj.output is None

    def test_batch_results_response(self) -> None:
        data = {
            "id": "batch_1",
            "items": [{"ok": True, "id": "run_1"}],
        }
        obj = BatchResultsResponse.model_validate(data)
        assert obj.id == "batch_1"
        assert len(obj.items) == 1

    def test_batch_error_item(self) -> None:
        data = {
            "index": 2,
            "taskIdentifier": "my-task",
            "error": {"message": "bad"},
            "errorCode": "VALIDATION_ERROR",
        }
        obj = BatchErrorItem.model_validate(data)
        assert obj.index == 2
        assert obj.error_code == "VALIDATION_ERROR"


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


class TestBulkActionModels:
    def test_bulk_action_counts(self) -> None:
        data = {"total": 100, "success": 95, "failure": 5}
        obj = BulkActionCounts.model_validate(data)
        assert obj.total == 100

    def test_bulk_action_object(self) -> None:
        data = {
            "id": "bulk_1234",
            "type": "CANCEL",
            "status": "COMPLETED",
            "counts": {"total": 10, "success": 10, "failure": 0},
            "createdAt": "2026-01-01T00:00:00Z",
            "name": "my-bulk",
            "completedAt": "2026-01-01T00:01:00Z",
        }
        obj = BulkActionObject.model_validate(data)
        assert isinstance(obj.counts, BulkActionCounts)
        assert obj.type == "CANCEL"

    def test_bulk_action_filter_scalar_status(self) -> None:
        data = {"status": "EXECUTING"}
        obj = BulkActionFilter.model_validate(data)
        assert obj.status == "EXECUTING"

    def test_bulk_action_filter_list_status(self) -> None:
        data = {"status": ["EXECUTING", "QUEUED"]}
        obj = BulkActionFilter.model_validate(data)
        assert obj.status == ["EXECUTING", "QUEUED"]

    def test_bulk_action_filter_queue_type_name(self) -> None:
        data = {"queue": {"type": "task", "name": "my-queue"}}
        obj = BulkActionFilter.model_validate(data)
        assert isinstance(obj.queue, QueueTypeName)

    def test_bulk_action_filter_queue_list(self) -> None:
        data = {
            "queue": [
                {"type": "task", "name": "q1"},
                {"type": "custom", "name": "q2"},
            ]
        }
        obj = BulkActionFilter.model_validate(data)
        assert isinstance(obj.queue, list)
        assert len(obj.queue) == 2

    def test_bulk_action_filter_time_as_datetime(self) -> None:
        data = {"from": "2026-01-01T00:00:00Z"}
        obj = BulkActionFilter.model_validate(data)
        assert obj.from_ == "2026-01-01T00:00:00Z"

    def test_bulk_action_filter_time_as_number(self) -> None:
        data = {"from": 1735689600000}
        obj = BulkActionFilter.model_validate(data)
        assert obj.from_ == 1735689600000

    def test_cancel_by_filter_body(self) -> None:
        data = {
            "action": "cancel",
            "filter": {"status": "EXECUTING"},
            "name": "bulk-cancel",
        }
        obj = CancelByFilterBody.model_validate(data)
        assert obj.action == "cancel"
        assert isinstance(obj.filter, BulkActionFilter)

    def test_cancel_by_run_ids_body(self) -> None:
        data = {
            "action": "cancel",
            "runIds": ["run_1", "run_2"],
        }
        obj = CancelByRunIdsBody.model_validate(data)
        assert obj.action == "cancel"
        assert len(obj.run_ids) == 2

    def test_replay_by_filter_body(self) -> None:
        data = {
            "action": "replay",
            "filter": {"status": "FAILED"},
            "targetRegion": "us-east-1",
        }
        obj = ReplayByFilterBody.model_validate(data)
        assert obj.action == "replay"
        assert obj.target_region == "us-east-1"

    def test_replay_by_run_ids_body(self) -> None:
        data = {
            "action": "replay",
            "runIds": ["run_1"],
            "targetRegion": "eu-west-1",
        }
        obj = ReplayByRunIdsBody.model_validate(data)
        assert obj.action == "replay"

    def test_create_bulk_action_union_cancel_filter(self) -> None:
        data = {"action": "cancel", "filter": {"status": "EXECUTING"}}
        obj = CreateBulkActionRequestBody.validate_python(data)
        assert isinstance(obj, CancelByFilterBody)

    def test_create_bulk_action_union_cancel_run_ids(self) -> None:
        data = {"action": "cancel", "runIds": ["run_1"]}
        obj = CreateBulkActionRequestBody.validate_python(data)
        assert isinstance(obj, CancelByRunIdsBody)

    def test_create_bulk_action_union_replay_filter(self) -> None:
        data = {"action": "replay", "filter": {"status": "FAILED"}}
        obj = CreateBulkActionRequestBody.validate_python(data)
        assert isinstance(obj, ReplayByFilterBody)

    def test_create_bulk_action_union_replay_run_ids(self) -> None:
        data = {"action": "replay", "runIds": ["run_1"]}
        obj = CreateBulkActionRequestBody.validate_python(data)
        assert isinstance(obj, ReplayByRunIdsBody)

    def test_create_bulk_action_response(self) -> None:
        obj = CreateBulkActionResponse.model_validate({"id": "bulk_1234"})
        assert obj.id == "bulk_1234"

    def test_abort_bulk_action_response(self) -> None:
        obj = AbortBulkActionResponse.model_validate({"id": "bulk_1234"})
        assert obj.id == "bulk_1234"

    def test_list_bulk_actions_result(self) -> None:
        data = {
            "data": [
                {
                    "id": "bulk_1",
                    "type": "CANCEL",
                    "status": "PENDING",
                    "counts": {"total": 0, "success": 0, "failure": 0},
                    "createdAt": "2026-01-01T00:00:00Z",
                }
            ],
            "pagination": {"next": "bulk_2"},
        }
        obj = ListBulkActionsResult.model_validate(data)
        assert len(obj.data) == 1


class TestErrorModels:
    def test_error_object_full(self) -> None:
        data = {
            "id": "error_8f3b2a1c9d4e5f60",
            "fingerprint": "TypeError:foo",
            "taskIdentifier": "my-task",
            "errorType": "TypeError",
            "errorMessage": "Cannot read properties of undefined",
            "status": "unresolved",
            "count": 42,
            "firstSeen": "2026-01-01T00:00:00Z",
            "lastSeen": "2026-12-01T00:00:00Z",
            "affectedVersions": ["v1.0.0", "v1.1.0"],
            "resolvedAt": None,
            "resolvedInVersion": None,
            "resolvedBy": None,
            "ignoredAt": None,
            "ignoredUntil": None,
            "ignoredReason": None,
            "ignoredByUserId": None,
            "ignoredUntilOccurrenceRate": None,
            "ignoredUntilTotalOccurrences": None,
        }
        obj = ErrorObject.model_validate(data)
        assert obj.error_type == "TypeError"
        assert obj.count == 42
        assert len(obj.affected_versions) == 2
        assert obj.status == "unresolved"

    def test_error_list_item(self) -> None:
        data = {
            "id": "error_1",
            "fingerprint": "err:1",
            "taskIdentifier": "my-task",
            "errorType": "Error",
            "errorMessage": "oops",
            "status": "resolved",
            "count": 1,
            "firstSeen": "2026-01-01T00:00:00Z",
            "lastSeen": "2026-01-01T00:00:00Z",
        }
        obj = ErrorListItem.model_validate(data)
        assert obj.status == "resolved"

    def test_error_object_status_literal(self) -> None:
        assert "ignored" in ErrorObjectStatus.__args__

    def test_resolve_error_body(self) -> None:
        obj = ResolveErrorBody.model_validate({"resolvedInVersion": "v2.0.0"})
        assert obj.resolved_in_version == "v2.0.0"
        empty = ResolveErrorBody.model_validate({})
        assert empty.resolved_in_version is None

    def test_ignore_error_body(self) -> None:
        data = {
            "duration": 86400000,
            "occurrenceRate": 10.5,
            "totalOccurrences": 100,
            "reason": "Known issue, will fix next sprint",
        }
        obj = IgnoreErrorBody.model_validate(data)
        assert obj.duration == 86400000
        assert obj.occurrence_rate == 10.5

    def test_list_errors_result(self) -> None:
        data = {
            "data": [
                {
                    "id": "error_1",
                    "fingerprint": "err:1",
                    "taskIdentifier": "task",
                    "errorType": "Error",
                    "errorMessage": "oops",
                    "status": "unresolved",
                    "count": 1,
                    "firstSeen": "2026-01-01T00:00:00Z",
                    "lastSeen": "2026-01-01T00:00:00Z",
                }
            ],
            "pagination": {},
        }
        obj = ListErrorsResult.model_validate(data)
        assert len(obj.data) == 1


class TestExportsComplete:
    def test_all_tier2_types_importable_from_types(self) -> None:
        from triggerdev import types

        tier2_names = [
            "BatchErrorItem",
            "BatchObject",
            "BatchResultItem",
            "BatchResultsResponse",
            "BatchResultUsage",
            "BatchStatus",
            "SessionTriggerConfig",
            "SessionObject",
            "CreateSessionRequestBody",
            "CreatedSessionResponseBody",
            "UpdateSessionRequestBody",
            "CloseSessionRequestBody",
            "SessionsPagination",
            "ListSessionsResult",
            "WaitpointTokenObject",
            "CreateWaitpointTokenRequest",
            "CreateWaitpointTokenResponse",
            "CompleteWaitpointTokenRequest",
            "CompleteWaitpointTokenResponse",
            "WaitpointsPagination",
            "ListWaitpointTokensResult",
            "WaitpointTokenStatus",
            "WebhookEndpointObject",
            "WebhookEndpointSubscriber",
            "WebhookEndpointDetailObject",
            "WebhookDeliveryEndpoint",
            "WebhookDeliveryListItem",
            "WebhookDeliveryTarget",
            "WebhookDeliveryTargetWaiters",
            "WebhookDeliveryObject",
            "WebhookDeliveryStatus",
            "WebhookEndpointStatus",
            "WebhookSecretProvisioning",
            "WebhookPreviousSecretTtlSeconds",
            "WebhookTargetType",
            "WebhookTargetStatus",
            "RotateWebhookEndpointSecretResponse",
            "SetWebhookEndpointSecretResponse",
            "CreateWebhookWaiterRequest",
            "CreateWebhookWaiterResponse",
            "WebhookWaiterErrorResponse",
            "WebhookWaiterErrorCode",
            "WebhookWaiterErrorReason",
            "CancelWebhookWaiterResponse",
            "ReplayWebhookDeliveryResponse",
            "WebhookDeliveriesPagination",
            "ListWebhookDeliveriesResult",
            "ListWebhookEndpointsResult",
            "BulkActionCounts",
            "BulkActionObject",
            "BulkActionFilter",
            "BulkActionType",
            "BulkActionStatus",
            "CancelByFilterBody",
            "CancelByRunIdsBody",
            "ReplayByFilterBody",
            "ReplayByRunIdsBody",
            "CreateBulkActionRequestBody",
            "CreateBulkActionResponse",
            "AbortBulkActionResponse",
            "BulkActionsPagination",
            "ListBulkActionsResult",
            "ErrorObject",
            "ErrorListItem",
            "ErrorObjectStatus",
            "ResolveErrorBody",
            "IgnoreErrorBody",
            "ErrorsPagination",
            "ListErrorsResult",
            "QueueTypeName",
            "QueueType",
        ]
        for name in tier2_names:
            assert hasattr(types, name), f"types.{name} not exported"
            assert name in types.__all__, f"{name} not in types.__all__"
