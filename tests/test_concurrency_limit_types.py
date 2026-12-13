"""Tests for concurrency-limit Pydantic models.

Verifies JSON roundtrip, alias resolution, required vs optional,
nullable handling, nested bounds objects, model_validator enforcement,
offset-based pagination, and request body serialization.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from triggerdev.types.concurrency_limits import (
    ConcurrencyLimitAction,
    ConcurrencyLimitBounds,
    ConcurrencyLimitKeyBounds,
    ConcurrencyLimitKeyObject,
    ConcurrencyLimitObject,
    ConcurrencyLimitsPagination,
    ListConcurrencyLimitsResult,
    OverrideConcurrencyLimitBoundsRequestBody,
    OverrideConcurrencyLimitKeyRequestBody,
    PauseConcurrencyLimitRequestBody,
    ResetConcurrencyLimitRequestBody,
)


class TestConcurrencyLimitAction:
    def test_literal_values(self) -> None:
        assert "pause" in ConcurrencyLimitAction.__args__
        assert "resume" in ConcurrencyLimitAction.__args__
        assert len(ConcurrencyLimitAction.__args__) == 2


class TestConcurrencyLimitBounds:
    def test_full_roundtrip(self) -> None:
        data = {
            "current": 10,
            "base": 10,
            "override": 5,
            "overriddenAt": "2026-01-15T12:00:00Z",
        }
        obj = ConcurrencyLimitBounds.model_validate(data)
        assert obj.current == 10
        assert obj.base == 10
        assert obj.override == 5
        assert obj.overridden_at is not None
        dumped = obj.model_dump(by_alias=True)
        assert "overriddenAt" in dumped

    def test_all_fields_nullable(self) -> None:
        data = {
            "current": None,
            "base": None,
            "override": None,
            "overriddenAt": None,
        }
        obj = ConcurrencyLimitBounds.model_validate(data)
        assert obj.current is None
        assert obj.base is None
        assert obj.override is None
        assert obj.overridden_at is None

    def test_all_fields_optional(self) -> None:
        obj = ConcurrencyLimitBounds.model_validate({})
        assert obj.current is None
        assert obj.overridden_at is None


class TestConcurrencyLimitKeyBounds:
    def test_full_roundtrip(self) -> None:
        data = {
            "current": 3,
            "base": 1,
            "override": 3,
            "expiresAt": "2026-10-16T12:00:00Z",
        }
        obj = ConcurrencyLimitKeyBounds.model_validate(data)
        assert obj.current == 3
        assert obj.base == 1
        assert obj.override == 3
        assert obj.expires_at is not None
        dumped = obj.model_dump(by_alias=True)
        assert "expiresAt" in dumped

    def test_all_fields_optional(self) -> None:
        obj = ConcurrencyLimitKeyBounds.model_validate({})
        assert obj.current is None
        assert obj.expires_at is None

    def test_has_expires_at_not_overridden_at(self) -> None:
        obj = ConcurrencyLimitKeyBounds.model_validate({})
        assert hasattr(obj, "expires_at")
        assert not hasattr(obj, "overridden_at")


class TestConcurrencyLimitObject:
    def test_full_object(self) -> None:
        data = {
            "id": "climit_abcdef123456",
            "name": "openai",
            "perKey": {
                "current": None,
                "base": None,
                "override": None,
                "overriddenAt": None,
            },
            "total": {
                "current": 25,
                "base": 25,
                "override": None,
                "overriddenAt": None,
            },
            "running": 14,
            "queued": 100,
            "paused": False,
        }
        obj = ConcurrencyLimitObject.model_validate(data)
        assert obj.id == "climit_abcdef123456"
        assert obj.name == "openai"
        assert isinstance(obj.per_key, ConcurrencyLimitBounds)
        assert isinstance(obj.total, ConcurrencyLimitBounds)
        assert obj.per_key.current is None
        assert obj.total.current == 25
        assert obj.running == 14
        assert obj.queued == 100
        assert obj.paused is False

    def test_paused_optional(self) -> None:
        data = {
            "id": "climit_1",
            "name": "test",
            "perKey": {},
            "total": {},
            "running": 0,
            "queued": 0,
        }
        obj = ConcurrencyLimitObject.model_validate(data)
        assert obj.paused is None

    def test_missing_required_field_rejected(self) -> None:
        data = {
            "id": "climit_1",
            "name": "test",
            "perKey": {},
            "total": {},
            "running": 0,
        }
        with pytest.raises(ValidationError):
            ConcurrencyLimitObject.model_validate(data)

    def test_alias_serialization(self) -> None:
        data = {
            "id": "climit_1",
            "name": "test",
            "perKey": {"current": 5},
            "total": {"current": 10},
            "running": 0,
            "queued": 0,
        }
        obj = ConcurrencyLimitObject.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "perKey" in dumped
        assert "per_key" not in dumped


class TestConcurrencyLimitKeyObject:
    def test_full_object(self) -> None:
        data = {
            "name": "subagents",
            "concurrencyKey": "session_abc123",
            "perKey": {
                "current": 3,
                "base": 1,
                "override": 3,
                "expiresAt": "2026-10-16T12:00:00.000Z",
            },
            "running": 2,
            "paused": False,
        }
        obj = ConcurrencyLimitKeyObject.model_validate(data)
        assert obj.name == "subagents"
        assert obj.concurrency_key == "session_abc123"
        assert isinstance(obj.per_key, ConcurrencyLimitKeyBounds)
        assert obj.per_key.override == 3
        assert obj.per_key.expires_at is not None
        assert obj.running == 2
        assert obj.paused is False

    def test_paused_required(self) -> None:
        data = {
            "name": "test",
            "concurrencyKey": "key1",
            "perKey": {},
            "running": 0,
        }
        with pytest.raises(ValidationError):
            ConcurrencyLimitKeyObject.model_validate(data)

    def test_alias_serialization(self) -> None:
        data = {
            "name": "test",
            "concurrencyKey": "key1",
            "perKey": {},
            "running": 0,
            "paused": True,
        }
        obj = ConcurrencyLimitKeyObject.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "concurrencyKey" in dumped
        assert "concurrency_key" not in dumped


class TestOverrideConcurrencyLimitBoundsRequestBody:
    def test_per_key_only(self) -> None:
        data = {"perKey": 50}
        obj = OverrideConcurrencyLimitBoundsRequestBody.model_validate(data)
        assert obj.per_key == 50
        assert obj.total is None

    def test_total_only(self) -> None:
        data = {"total": 100}
        obj = OverrideConcurrencyLimitBoundsRequestBody.model_validate(data)
        assert obj.per_key is None
        assert obj.total == 100

    def test_both_set(self) -> None:
        data = {"perKey": 10, "total": 50}
        obj = OverrideConcurrencyLimitBoundsRequestBody.model_validate(data)
        assert obj.per_key == 10
        assert obj.total == 50

    def test_neither_set_rejected(self) -> None:
        with pytest.raises(ValidationError):
            OverrideConcurrencyLimitBoundsRequestBody.model_validate({})

    def test_both_none_rejected(self) -> None:
        with pytest.raises(ValidationError):
            OverrideConcurrencyLimitBoundsRequestBody.model_validate({"perKey": None, "total": None})

    def test_zero_allowed(self) -> None:
        data = {"total": 0}
        obj = OverrideConcurrencyLimitBoundsRequestBody.model_validate(data)
        assert obj.total == 0

    def test_max_allowed(self) -> None:
        data = {"perKey": 100000}
        obj = OverrideConcurrencyLimitBoundsRequestBody.model_validate(data)
        assert obj.per_key == 100000

    def test_exceeds_max_rejected(self) -> None:
        with pytest.raises(ValidationError):
            OverrideConcurrencyLimitBoundsRequestBody.model_validate({"total": 100001})

    def test_negative_rejected(self) -> None:
        with pytest.raises(ValidationError):
            OverrideConcurrencyLimitBoundsRequestBody.model_validate({"perKey": -1})

    def test_alias_serialization(self) -> None:
        obj = OverrideConcurrencyLimitBoundsRequestBody(per_key=25)
        dumped = obj.model_dump(by_alias=True, exclude_none=True)
        assert "perKey" in dumped
        assert dumped["perKey"] == 25


class TestOverrideConcurrencyLimitKeyRequestBody:
    def test_basic(self) -> None:
        data = {"concurrencyKey": "user-123", "perKey": 5}
        obj = OverrideConcurrencyLimitKeyRequestBody.model_validate(data)
        assert obj.concurrency_key == "user-123"
        assert obj.per_key == 5
        assert obj.ttl is None

    def test_with_string_ttl(self) -> None:
        data = {"concurrencyKey": "user-123", "perKey": 10, "ttl": "7d"}
        obj = OverrideConcurrencyLimitKeyRequestBody.model_validate(data)
        assert obj.ttl == "7d"

    def test_with_int_ttl(self) -> None:
        data = {"concurrencyKey": "user-123", "perKey": 10, "ttl": 86400}
        obj = OverrideConcurrencyLimitKeyRequestBody.model_validate(data)
        assert obj.ttl == 86400

    def test_missing_required_rejected(self) -> None:
        with pytest.raises(ValidationError):
            OverrideConcurrencyLimitKeyRequestBody.model_validate({"concurrencyKey": "user-123"})

    def test_zero_per_key_allowed(self) -> None:
        data = {"concurrencyKey": "user-123", "perKey": 0}
        obj = OverrideConcurrencyLimitKeyRequestBody.model_validate(data)
        assert obj.per_key == 0

    def test_exceeds_max_rejected(self) -> None:
        with pytest.raises(ValidationError):
            OverrideConcurrencyLimitKeyRequestBody.model_validate({"concurrencyKey": "user-123", "perKey": 100001})

    def test_alias_serialization(self) -> None:
        obj = OverrideConcurrencyLimitKeyRequestBody(concurrency_key="k1", per_key=10, ttl="1h")
        dumped = obj.model_dump(by_alias=True, exclude_none=True)
        assert "concurrencyKey" in dumped
        assert "perKey" in dumped
        assert dumped["ttl"] == "1h"


class TestPauseConcurrencyLimitRequestBody:
    def test_pause(self) -> None:
        obj = PauseConcurrencyLimitRequestBody.model_validate({"action": "pause"})
        assert obj.action == "pause"

    def test_resume(self) -> None:
        obj = PauseConcurrencyLimitRequestBody.model_validate({"action": "resume"})
        assert obj.action == "resume"

    def test_missing_action_rejected(self) -> None:
        with pytest.raises(ValidationError):
            PauseConcurrencyLimitRequestBody.model_validate({})

    def test_invalid_action_rejected(self) -> None:
        with pytest.raises(ValidationError):
            PauseConcurrencyLimitRequestBody.model_validate({"action": "stop"})


class TestResetConcurrencyLimitRequestBody:
    def test_empty_body(self) -> None:
        obj = ResetConcurrencyLimitRequestBody.model_validate({})
        assert obj.concurrency_key is None

    def test_with_key(self) -> None:
        obj = ResetConcurrencyLimitRequestBody.model_validate({"concurrencyKey": "user-123"})
        assert obj.concurrency_key == "user-123"

    def test_alias_serialization(self) -> None:
        obj = ResetConcurrencyLimitRequestBody(concurrency_key="k1")
        dumped = obj.model_dump(by_alias=True, exclude_none=True)
        assert "concurrencyKey" in dumped


class TestConcurrencyLimitsPagination:
    def test_full_pagination(self) -> None:
        data = {"currentPage": 2, "totalPages": 5, "count": 50}
        obj = ConcurrencyLimitsPagination.model_validate(data)
        assert obj.current_page == 2
        assert obj.total_pages == 5
        assert obj.count == 50

    def test_all_fields_optional(self) -> None:
        obj = ConcurrencyLimitsPagination.model_validate({})
        assert obj.current_page is None
        assert obj.total_pages is None
        assert obj.count is None

    def test_alias_serialization(self) -> None:
        data = {"currentPage": 1, "totalPages": 1, "count": 3}
        obj = ConcurrencyLimitsPagination.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "currentPage" in dumped
        assert "totalPages" in dumped


class TestListConcurrencyLimitsResult:
    def test_full_result(self) -> None:
        data = {
            "data": [
                {
                    "id": "climit_1",
                    "name": "openai",
                    "perKey": {},
                    "total": {"current": 25, "base": 25},
                    "running": 14,
                    "queued": 100,
                    "paused": False,
                }
            ],
            "pagination": {"currentPage": 1, "totalPages": 3, "count": 25},
        }
        obj = ListConcurrencyLimitsResult.model_validate(data)
        assert obj.data is not None
        assert len(obj.data) == 1
        assert isinstance(obj.data[0], ConcurrencyLimitObject)
        assert obj.pagination is not None
        assert obj.pagination.current_page == 1

    def test_empty_response(self) -> None:
        obj = ListConcurrencyLimitsResult.model_validate({})
        assert obj.data is None
        assert obj.pagination is None

    def test_empty_data(self) -> None:
        data = {"data": [], "pagination": {}}
        obj = ListConcurrencyLimitsResult.model_validate(data)
        assert obj.data == []


class TestPublicApiExport:
    def test_all_types_importable(self) -> None:
        import triggerdev.types as t

        assert t.ConcurrencyLimitAction is ConcurrencyLimitAction
        assert t.ConcurrencyLimitBounds is ConcurrencyLimitBounds
        assert t.ConcurrencyLimitKeyBounds is ConcurrencyLimitKeyBounds
        assert t.ConcurrencyLimitKeyObject is ConcurrencyLimitKeyObject
        assert t.ConcurrencyLimitObject is ConcurrencyLimitObject
        assert t.ConcurrencyLimitsPagination is ConcurrencyLimitsPagination
        assert t.ListConcurrencyLimitsResult is ListConcurrencyLimitsResult
        assert t.OverrideConcurrencyLimitBoundsRequestBody is OverrideConcurrencyLimitBoundsRequestBody
        assert t.OverrideConcurrencyLimitKeyRequestBody is OverrideConcurrencyLimitKeyRequestBody
        assert t.PauseConcurrencyLimitRequestBody is PauseConcurrencyLimitRequestBody
        assert t.ResetConcurrencyLimitRequestBody is ResetConcurrencyLimitRequestBody
