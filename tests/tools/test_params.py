"""Tests for triggerdev.tools._params."""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from triggerdev.tools._params import (
    BatchTriggerTaskParams,
    CancelRunParams,
    CreateScheduleParams,
    DeleteScheduleParams,
    GetRunParams,
    GetRunResultParams,
    ListRunsParams,
    ListSchedulesParams,
    ReplayRunParams,
    TriggerTaskParams,
)

ALL_PARAM_MODELS: list[type[BaseModel]] = [
    TriggerTaskParams,
    BatchTriggerTaskParams,
    ListRunsParams,
    GetRunParams,
    GetRunResultParams,
    CancelRunParams,
    ReplayRunParams,
    ListSchedulesParams,
    CreateScheduleParams,
    DeleteScheduleParams,
]


class TestParamModelsAreNotApiModels:
    """Tool param models must NOT inherit from _ApiModel."""

    @pytest.mark.parametrize("model", ALL_PARAM_MODELS)
    def test_not_api_model(self, model: type[BaseModel]) -> None:
        from triggerdev._models import _ApiModel

        assert not issubclass(model, _ApiModel)

    @pytest.mark.parametrize("model", ALL_PARAM_MODELS)
    def test_is_base_model(self, model: type[BaseModel]) -> None:
        assert issubclass(model, BaseModel)


class TestSchemaQuality:
    """Schemas must be LLM-friendly: no $ref, no $defs, all fields described."""

    @pytest.mark.parametrize("model", ALL_PARAM_MODELS)
    def test_no_refs(self, model: type[BaseModel]) -> None:
        schema = model.model_json_schema()
        schema_str = str(schema)
        assert "$ref" not in schema_str
        assert "$defs" not in schema_str

    @pytest.mark.parametrize("model", ALL_PARAM_MODELS)
    def test_all_fields_have_descriptions(self, model: type[BaseModel]) -> None:
        schema = model.model_json_schema()
        for field_name, field_schema in schema.get("properties", {}).items():
            assert "description" in field_schema, f"{model.__name__}.{field_name} missing description"

    @pytest.mark.parametrize("model", ALL_PARAM_MODELS)
    def test_snake_case_property_names(self, model: type[BaseModel]) -> None:
        schema = model.model_json_schema()
        for field_name in schema.get("properties", {}):
            assert field_name == field_name.lower(), f"{model.__name__}.{field_name} is not snake_case"


class TestTriggerTaskParams:
    def test_required_fields(self) -> None:
        schema = TriggerTaskParams.model_json_schema()
        assert "task_id" in schema["required"]

    def test_payload_optional(self) -> None:
        params = TriggerTaskParams(task_id="my-task")
        assert params.payload == {}

    def test_payload_accepts_dict(self) -> None:
        params = TriggerTaskParams(
            task_id="my-task",
            payload={"url": "https://example.com"},
        )
        assert params.payload == {"url": "https://example.com"}


class TestBatchTriggerTaskParams:
    def test_required_fields(self) -> None:
        schema = BatchTriggerTaskParams.model_json_schema()
        assert "task_id" in schema["required"]
        assert "items" in schema["required"]


class TestListRunsParams:
    def test_all_optional(self) -> None:
        params = ListRunsParams()
        assert params.status is None
        assert params.task_identifier is None
        assert params.tag is None
        assert params.page_size is None

    def test_status_accepts_strings(self) -> None:
        params = ListRunsParams(status=["COMPLETED", "EXECUTING"])
        assert params.status == ["COMPLETED", "EXECUTING"]


class TestCreateScheduleParams:
    def test_required_fields(self) -> None:
        schema = CreateScheduleParams.model_json_schema()
        assert "task" in schema["required"]
        assert "cron" in schema["required"]
        assert "deduplication_key" in schema["required"]

    def test_external_id_optional(self) -> None:
        params = CreateScheduleParams(
            task="my-task",
            cron="0 * * * *",
            deduplication_key="my-task:hourly",
        )
        assert params.external_id is None
