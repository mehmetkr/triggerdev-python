"""Tests for triggerdev.tools._core."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import BaseModel, Field

from triggerdev.tools._core import ToolDefinition, get_tool_definitions


class _DummyParams(BaseModel):
    name: str = Field(description="A name")


def _dummy_execute(params: dict[str, Any]) -> str:
    return "ok"


class TestToolDefinition:
    def test_frozen(self) -> None:
        defn = ToolDefinition(
            name="test_tool",
            description="A test tool.",
            parameters_schema=_DummyParams,
            is_read_only=True,
            execute=_dummy_execute,
        )
        with pytest.raises(AttributeError):
            defn.name = "changed"  # type: ignore[misc]

    def test_fields(self) -> None:
        defn = ToolDefinition(
            name="test_tool",
            description="A test tool.",
            parameters_schema=_DummyParams,
            is_read_only=False,
            execute=_dummy_execute,
        )
        assert defn.name == "test_tool"
        assert defn.description == "A test tool."
        assert defn.parameters_schema is _DummyParams
        assert defn.is_read_only is False
        assert defn.execute is _dummy_execute

    def test_name_validates_openai_regex(self) -> None:
        with pytest.raises(ValueError, match="name"):
            ToolDefinition(
                name="invalid name!",
                description="Bad name.",
                parameters_schema=_DummyParams,
                is_read_only=True,
                execute=_dummy_execute,
            )

    def test_name_max_length(self) -> None:
        with pytest.raises(ValueError, match="name"):
            ToolDefinition(
                name="a" * 65,
                description="Too long.",
                parameters_schema=_DummyParams,
                is_read_only=True,
                execute=_dummy_execute,
            )


class TestToolRegistry:
    def test_get_tool_definitions_returns_list(self) -> None:
        definitions = get_tool_definitions()
        assert isinstance(definitions, list)
        assert len(definitions) == 10

    def test_all_definitions_are_tool_definitions(self) -> None:
        for defn in get_tool_definitions():
            assert isinstance(defn, ToolDefinition)

    def test_all_names_unique(self) -> None:
        names = [d.name for d in get_tool_definitions()]
        assert len(names) == len(set(names))

    def test_expected_tool_names(self) -> None:
        names = {d.name for d in get_tool_definitions()}
        expected = {
            "trigger_task",
            "batch_trigger_task",
            "list_runs",
            "get_run",
            "get_run_result",
            "cancel_run",
            "replay_run",
            "list_schedules",
            "create_schedule",
            "delete_schedule",
        }
        assert names == expected

    def test_read_only_flags(self) -> None:
        defns = {d.name: d for d in get_tool_definitions()}
        assert defns["list_runs"].is_read_only is True
        assert defns["get_run"].is_read_only is True
        assert defns["get_run_result"].is_read_only is True
        assert defns["list_schedules"].is_read_only is True
        assert defns["trigger_task"].is_read_only is False
        assert defns["cancel_run"].is_read_only is False
        assert defns["delete_schedule"].is_read_only is False
