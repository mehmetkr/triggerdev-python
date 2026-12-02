"""Tests for bulk action, error, and shared addition Pydantic models.

Verifies JSON roundtrip, alias resolution, required vs optional,
oneOf union via TypeAdapter, nullable handling, and Literal enums.
"""

from __future__ import annotations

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
from triggerdev.types.shared import QueueType, QueueTypeName


class TestSharedAdditions:
    def test_queue_type_name_roundtrip(self) -> None:
        data = {"type": "task", "name": "my-queue"}
        obj = QueueTypeName.model_validate(data)
        assert obj.type == "task"
        assert obj.name == "my-queue"
        assert obj.model_dump(by_alias=True) == data

    def test_queue_type_literal(self) -> None:
        assert QueueType.__args__ == ("task", "custom")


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
