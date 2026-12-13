"""Tests for queue Pydantic models.

Verifies JSON roundtrip, alias resolution, required vs optional,
nullable handling, Literal enums, offset-based pagination,
and request body serialization.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from triggerdev.types.queues import (
    ListQueuesResult,
    OverrideQueueConcurrencyRequestBody,
    PauseQueueRequestBody,
    QueueConcurrency,
    QueueObject,
    QueuesPagination,
    QueueVersion,
    ResetQueueConcurrencyRequestBody,
)


class TestQueueVersion:
    def test_literal_values(self) -> None:
        assert "V1" in QueueVersion.__args__
        assert "V2" in QueueVersion.__args__
        assert len(QueueVersion.__args__) == 2


class TestQueueConcurrency:
    def test_full_roundtrip(self) -> None:
        data = {
            "current": 10,
            "base": 10,
            "override": 5,
            "overriddenAt": "2026-01-15T12:00:00Z",
            "overriddenBy": "user_abc",
        }
        obj = QueueConcurrency.model_validate(data)
        assert obj.current == 10
        assert obj.base == 10
        assert obj.override == 5
        assert obj.overridden_at is not None
        assert obj.overridden_by == "user_abc"
        dumped = obj.model_dump(by_alias=True)
        assert dumped["overriddenAt"] is not None
        assert dumped["overriddenBy"] == "user_abc"

    def test_all_fields_nullable(self) -> None:
        data = {
            "current": None,
            "base": None,
            "override": None,
            "overriddenAt": None,
            "overriddenBy": None,
        }
        obj = QueueConcurrency.model_validate(data)
        assert obj.current is None
        assert obj.base is None
        assert obj.override is None
        assert obj.overridden_at is None
        assert obj.overridden_by is None

    def test_all_fields_optional(self) -> None:
        obj = QueueConcurrency.model_validate({})
        assert obj.current is None
        assert obj.base is None
        assert obj.override is None
        assert obj.overridden_at is None
        assert obj.overridden_by is None


class TestQueueObject:
    def test_full_v1_queue(self) -> None:
        data = {
            "id": "queue_1234",
            "name": "my-task-id",
            "type": "task",
            "version": "V1",
            "running": 5,
            "queued": 10,
            "paused": False,
            "concurrencyLimit": 10,
            "concurrency": {
                "current": 10,
                "base": 10,
                "override": None,
                "overriddenAt": None,
                "overriddenBy": None,
            },
        }
        obj = QueueObject.model_validate(data)
        assert obj.id == "queue_1234"
        assert obj.name == "my-task-id"
        assert obj.type == "task"
        assert obj.version == "V1"
        assert obj.running == 5
        assert obj.queued == 10
        assert obj.paused is False
        assert obj.concurrency_limit == 10
        assert isinstance(obj.concurrency, QueueConcurrency)
        assert obj.concurrency.current == 10

    def test_v2_queue_no_concurrency(self) -> None:
        data = {
            "id": "queue_5678",
            "name": "my-custom-queue",
            "type": "custom",
            "version": "V2",
            "running": 0,
            "queued": 3,
            "paused": True,
            "concurrencyLimit": None,
        }
        obj = QueueObject.model_validate(data)
        assert obj.version == "V2"
        assert obj.concurrency_limit is None
        assert obj.concurrency is None
        assert obj.paused is True

    def test_minimal_required_fields(self) -> None:
        data = {
            "id": "queue_min",
            "name": "minimal",
            "type": "task",
            "version": "V1",
            "running": 0,
            "queued": 0,
            "paused": False,
        }
        obj = QueueObject.model_validate(data)
        assert obj.concurrency_limit is None
        assert obj.concurrency is None

    def test_missing_required_field_rejected(self) -> None:
        data = {
            "id": "queue_1",
            "name": "test",
            "type": "task",
            "version": "V1",
            "running": 0,
            "queued": 0,
        }
        with pytest.raises(ValidationError):
            QueueObject.model_validate(data)

    def test_alias_serialization(self) -> None:
        data = {
            "id": "queue_1",
            "name": "test",
            "type": "task",
            "version": "V1",
            "running": 0,
            "queued": 0,
            "paused": False,
            "concurrencyLimit": 20,
        }
        obj = QueueObject.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "concurrencyLimit" in dumped
        assert "concurrency_limit" not in dumped


class TestPauseQueueRequestBody:
    def test_pause_action(self) -> None:
        data = {"action": "pause"}
        obj = PauseQueueRequestBody.model_validate(data)
        assert obj.action == "pause"
        assert obj.type is None

    def test_resume_with_type(self) -> None:
        data = {"action": "resume", "type": "task"}
        obj = PauseQueueRequestBody.model_validate(data)
        assert obj.action == "resume"
        assert obj.type == "task"

    def test_missing_action_rejected(self) -> None:
        with pytest.raises(ValidationError):
            PauseQueueRequestBody.model_validate({"type": "id"})

    def test_invalid_action_rejected(self) -> None:
        with pytest.raises(ValidationError):
            PauseQueueRequestBody.model_validate({"action": "stop"})

    def test_serialization_by_alias(self) -> None:
        obj = PauseQueueRequestBody(action="pause", type="custom")
        dumped = obj.model_dump(by_alias=True, exclude_none=True)
        assert dumped == {"action": "pause", "type": "custom"}


class TestOverrideQueueConcurrencyRequestBody:
    def test_basic_override(self) -> None:
        data = {"concurrencyLimit": 50}
        obj = OverrideQueueConcurrencyRequestBody.model_validate(data)
        assert obj.concurrency_limit == 50
        assert obj.type is None

    def test_with_type(self) -> None:
        data = {"concurrencyLimit": 100, "type": "task"}
        obj = OverrideQueueConcurrencyRequestBody.model_validate(data)
        assert obj.concurrency_limit == 100
        assert obj.type == "task"

    def test_missing_concurrency_limit_rejected(self) -> None:
        with pytest.raises(ValidationError):
            OverrideQueueConcurrencyRequestBody.model_validate({"type": "id"})

    def test_zero_allowed(self) -> None:
        data = {"concurrencyLimit": 0}
        obj = OverrideQueueConcurrencyRequestBody.model_validate(data)
        assert obj.concurrency_limit == 0

    def test_max_allowed(self) -> None:
        data = {"concurrencyLimit": 100000}
        obj = OverrideQueueConcurrencyRequestBody.model_validate(data)
        assert obj.concurrency_limit == 100000

    def test_exceeds_max_rejected(self) -> None:
        with pytest.raises(ValidationError):
            OverrideQueueConcurrencyRequestBody.model_validate({"concurrencyLimit": 100001})

    def test_negative_rejected(self) -> None:
        with pytest.raises(ValidationError):
            OverrideQueueConcurrencyRequestBody.model_validate({"concurrencyLimit": -1})

    def test_alias_serialization(self) -> None:
        obj = OverrideQueueConcurrencyRequestBody(concurrency_limit=25)
        dumped = obj.model_dump(by_alias=True, exclude_none=True)
        assert "concurrencyLimit" in dumped
        assert dumped["concurrencyLimit"] == 25


class TestResetQueueConcurrencyRequestBody:
    def test_empty_body(self) -> None:
        obj = ResetQueueConcurrencyRequestBody.model_validate({})
        assert obj.type is None

    def test_with_type(self) -> None:
        obj = ResetQueueConcurrencyRequestBody.model_validate({"type": "custom"})
        assert obj.type == "custom"


class TestQueuesPagination:
    def test_full_pagination(self) -> None:
        data = {"currentPage": 2, "totalPages": 5, "count": 50}
        obj = QueuesPagination.model_validate(data)
        assert obj.current_page == 2
        assert obj.total_pages == 5
        assert obj.count == 50

    def test_alias_serialization(self) -> None:
        data = {"currentPage": 1, "totalPages": 1, "count": 3}
        obj = QueuesPagination.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "currentPage" in dumped
        assert "totalPages" in dumped

    def test_all_fields_optional(self) -> None:
        obj = QueuesPagination.model_validate({})
        assert obj.current_page is None
        assert obj.total_pages is None
        assert obj.count is None


class TestListQueuesResult:
    def test_full_result(self) -> None:
        data = {
            "data": [
                {
                    "id": "queue_1",
                    "name": "task-1",
                    "type": "task",
                    "version": "V1",
                    "running": 2,
                    "queued": 5,
                    "paused": False,
                    "concurrencyLimit": 10,
                }
            ],
            "pagination": {"currentPage": 1, "totalPages": 3, "count": 25},
        }
        obj = ListQueuesResult.model_validate(data)
        assert len(obj.data) == 1
        assert isinstance(obj.data[0], QueueObject)
        assert isinstance(obj.pagination, QueuesPagination)
        assert obj.pagination.current_page == 1

    def test_empty_data(self) -> None:
        data = {"data": [], "pagination": {"currentPage": 1, "totalPages": 0, "count": 0}}
        obj = ListQueuesResult.model_validate(data)
        assert obj.data == []

    def test_missing_data_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ListQueuesResult.model_validate({"pagination": {}})

    def test_missing_pagination_rejected(self) -> None:
        with pytest.raises(ValidationError):
            ListQueuesResult.model_validate({"data": []})


class TestPublicApiExport:
    def test_all_queue_types_importable(self) -> None:
        import triggerdev.types as t

        assert t.ListQueuesResult is ListQueuesResult
        assert t.OverrideQueueConcurrencyRequestBody is OverrideQueueConcurrencyRequestBody
        assert t.PauseQueueRequestBody is PauseQueueRequestBody
        assert t.QueueConcurrency is QueueConcurrency
        assert t.QueueObject is QueueObject
        assert t.QueuesPagination is QueuesPagination
        assert t.QueueVersion is QueueVersion
        assert t.ResetQueueConcurrencyRequestBody is ResetQueueConcurrencyRequestBody
