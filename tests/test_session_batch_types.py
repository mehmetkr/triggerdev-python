"""Tests for session and batch Pydantic models.

Verifies JSON roundtrip, alias resolution, required vs optional,
allOf inheritance, nullable handling, and Literal enums.
"""

from __future__ import annotations

from triggerdev.types.batches import (
    BatchErrorItem,
    BatchObject,
    BatchResultItem,
    BatchResultsResponse,
    BatchResultUsage,
    BatchStatus,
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


class TestSessionModels:
    def test_session_trigger_config_roundtrip(self) -> None:
        data = {
            "basePayload": {"prompt": "hello"},
            "machine": "small-1x",
            "queue": "chat-queue",
            "tags": ["env:prod"],
            "maxAttempts": 3,
            "maxDuration": 300,
            "lockToVersion": "v1.0.0",
            "region": "us-east-1",
            "idleTimeoutInSeconds": 600,
        }
        obj = SessionTriggerConfig.model_validate(data)
        assert obj.base_payload == {"prompt": "hello"}
        assert obj.max_attempts == 3
        assert obj.idle_timeout_in_seconds == 600
        dumped = obj.model_dump(by_alias=True)
        assert dumped["basePayload"] == {"prompt": "hello"}

    def test_session_object_full(self) -> None:
        data = {
            "id": "session_abc123",
            "externalId": "ext-1",
            "type": "chat.agent",
            "taskIdentifier": "my-chat",
            "triggerConfig": {"basePayload": {}},
            "currentRunId": "run_1",
            "tags": ["user:123"],
            "metadata": {"key": "value"},
            "closedAt": None,
            "closedReason": None,
            "expiresAt": "2026-02-01T00:00:00Z",
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T00:00:00Z",
        }
        obj = SessionObject.model_validate(data)
        assert obj.task_identifier == "my-chat"
        assert obj.external_id == "ext-1"
        assert obj.closed_at is None
        assert obj.tags == ["user:123"]

    def test_create_session_request_body(self) -> None:
        data = {
            "type": "chat.agent",
            "taskIdentifier": "my-chat",
            "triggerConfig": {"basePayload": {}},
            "externalId": "ext-1",
            "tags": ["env:prod"],
            "metadata": None,
            "expiresAt": "2026-02-01T00:00:00Z",
        }
        obj = CreateSessionRequestBody.model_validate(data)
        assert obj.type == "chat.agent"
        assert obj.trigger_config.base_payload == {}

    def test_created_session_response_inherits(self) -> None:
        data = {
            "id": "session_abc",
            "type": "chat.agent",
            "taskIdentifier": "my-chat",
            "tags": [],
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T00:00:00Z",
            "runId": "run_def456",
            "publicAccessToken": "pat_abc",
            "isCached": False,
        }
        obj = CreatedSessionResponseBody.model_validate(data)
        assert isinstance(obj, SessionObject)
        assert obj.run_id == "run_def456"
        assert obj.public_access_token == "pat_abc"
        assert obj.is_cached is False

    def test_update_session_request_body(self) -> None:
        data = {"tags": ["new-tag"], "metadata": {"k": "v"}, "externalId": "ext-2"}
        obj = UpdateSessionRequestBody.model_validate(data)
        assert obj.tags == ["new-tag"]
        assert obj.external_id == "ext-2"

    def test_close_session_request_body(self) -> None:
        obj = CloseSessionRequestBody.model_validate({"reason": "done"})
        assert obj.reason == "done"
        empty = CloseSessionRequestBody.model_validate({})
        assert empty.reason is None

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
            "pagination": {"next": "session_2", "previous": None},
        }
        obj = ListSessionsResult.model_validate(data)
        assert len(obj.data) == 1
        assert isinstance(obj.pagination, SessionsPagination)
        assert obj.pagination.next == "session_2"


class TestBatchModels:
    def test_batch_object_full(self) -> None:
        data = {
            "id": "batch_1",
            "status": "COMPLETED",
            "idempotencyKey": "key-1",
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-01T00:00:00Z",
            "runCount": 10,
            "runs": ["run_1", "run_2"],
            "successfulRunCount": 8,
            "failedRunCount": 2,
            "errors": [
                {
                    "index": 0,
                    "taskIdentifier": "my-task",
                    "error": {"message": "failed"},
                    "errorCode": "TIMEOUT",
                }
            ],
        }
        obj = BatchObject.model_validate(data)
        assert obj.status == "COMPLETED"
        assert obj.run_count == 10
        assert len(obj.errors) == 1
        assert isinstance(obj.errors[0], BatchErrorItem)

    def test_batch_object_minimal(self) -> None:
        obj = BatchObject.model_validate({})
        assert obj.id is None
        assert obj.status is None
        assert obj.runs is None

    def test_batch_status_literal(self) -> None:
        assert "PARTIAL_FAILED" in BatchStatus.__args__

    def test_batch_error_item(self) -> None:
        data = {
            "index": 2,
            "taskIdentifier": "my-task",
            "error": {"message": "oops"},
            "errorCode": "INTERNAL",
        }
        obj = BatchErrorItem.model_validate(data)
        assert obj.index == 2
        assert obj.error_code == "INTERNAL"

    def test_batch_result_item(self) -> None:
        data = {
            "ok": True,
            "id": "run_1",
            "output": '{"result": 42}',
            "outputType": "application/json",
            "usage": {"durationMs": 123.45},
            "taskIdentifier": "my-task",
        }
        obj = BatchResultItem.model_validate(data)
        assert obj.ok is True
        assert isinstance(obj.usage, BatchResultUsage)
        assert obj.usage.duration_ms == 123.45

    def test_batch_result_usage(self) -> None:
        obj = BatchResultUsage.model_validate({"durationMs": 99.9})
        assert obj.duration_ms == 99.9

    def test_batch_results_response(self) -> None:
        data = {
            "id": "batch_1",
            "items": [
                {"ok": True, "id": "run_1"},
                {"ok": False, "id": "run_2", "error": {"message": "fail"}},
            ],
        }
        obj = BatchResultsResponse.model_validate(data)
        assert len(obj.items) == 2
        assert obj.items[0].ok is True
        assert obj.items[1].ok is False
