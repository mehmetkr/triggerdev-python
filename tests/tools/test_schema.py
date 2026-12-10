"""Tests for triggerdev.tools._schema."""

from __future__ import annotations

from pydantic import BaseModel, Field

from triggerdev.tools._schema import clean_schema


class _SimpleModel(BaseModel):
    name: str = Field(description="A name")
    age: int = Field(description="An age")


class _NullableModel(BaseModel):
    value: str | None = Field(default=None, description="A value")


class _NestedInner(BaseModel):
    x: int = Field(description="X value")


class _NestedOuter(BaseModel):
    inner: _NestedInner = Field(description="Nested object")


class TestCleanSchema:
    def test_simple_model_passthrough(self) -> None:
        schema = clean_schema(_SimpleModel)
        assert "properties" in schema
        assert schema["properties"]["name"]["type"] == "string"
        assert "$ref" not in str(schema)
        assert "$defs" not in str(schema)

    def test_removes_title(self) -> None:
        schema = clean_schema(_SimpleModel)
        assert "title" not in schema
        for prop in schema.get("properties", {}).values():
            assert "title" not in prop

    def test_simplifies_nullable_anyof(self) -> None:
        schema = clean_schema(_NullableModel)
        value_schema = schema["properties"]["value"]
        assert "anyOf" not in value_schema
        assert value_schema["type"] == "string"

    def test_inlines_refs(self) -> None:
        schema = clean_schema(_NestedOuter)
        assert "$ref" not in str(schema)
        assert "$defs" not in str(schema)
        inner = schema["properties"]["inner"]
        assert "properties" in inner
        assert inner["properties"]["x"]["type"] == "integer"

    def test_preserves_descriptions(self) -> None:
        schema = clean_schema(_SimpleModel)
        assert schema["properties"]["name"]["description"] == "A name"

    def test_preserves_required(self) -> None:
        schema = clean_schema(_SimpleModel)
        assert "name" in schema["required"]
        assert "age" in schema["required"]

    def test_all_param_models_clean(self) -> None:
        """Every tool param model produces a clean schema."""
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

        models: list[type[BaseModel]] = [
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
        for model in models:
            schema = clean_schema(model)
            schema_str = str(schema)
            assert "$ref" not in schema_str, f"{model.__name__} has $ref"
            assert "$defs" not in schema_str, f"{model.__name__} has $defs"
            assert "title" not in schema, f"{model.__name__} has title"
