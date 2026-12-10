"""Tests for the public API surface of triggerdev.tools."""

from __future__ import annotations

from triggerdev.tools import ToolDefinition, get_tool_definitions


class TestPublicExports:
    def test_tool_definition_exported(self) -> None:
        assert ToolDefinition is not None

    def test_get_tool_definitions_exported(self) -> None:
        assert callable(get_tool_definitions)

    def test_executor_importable(self) -> None:
        from triggerdev.tools._executor import create_tool_executor

        assert callable(create_tool_executor)

    def test_schema_importable(self) -> None:
        from triggerdev.tools._schema import clean_schema

        assert callable(clean_schema)
