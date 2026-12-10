"""Tests for OpenAI and Anthropic adapters."""

from __future__ import annotations

import json

from triggerdev.tools._core import get_tool_definitions
from triggerdev.tools.anthropic import to_anthropic_tools
from triggerdev.tools.openai import to_openai_tools


class TestOpenAIAdapter:
    def test_returns_list_of_dicts(self) -> None:
        tools = to_openai_tools(get_tool_definitions())
        assert isinstance(tools, list)
        assert len(tools) == 10

    def test_format_matches_openai_spec(self) -> None:
        tools = to_openai_tools(get_tool_definitions())
        for tool in tools:
            assert tool["type"] == "function"
            fn = tool["function"]
            assert "name" in fn
            assert "description" in fn
            assert "parameters" in fn
            params = fn["parameters"]
            assert params["type"] == "object"
            assert "properties" in params

    def test_no_refs_in_parameters(self) -> None:
        tools = to_openai_tools(get_tool_definitions())
        for tool in tools:
            schema_str = json.dumps(tool["function"]["parameters"])
            assert "$ref" not in schema_str
            assert "$defs" not in schema_str

    def test_no_titles_in_parameters(self) -> None:
        tools = to_openai_tools(get_tool_definitions())
        for tool in tools:
            params = tool["function"]["parameters"]
            assert "title" not in params

    def test_trigger_task_schema(self) -> None:
        tools = to_openai_tools(get_tool_definitions())
        trigger = next(t for t in tools if t["function"]["name"] == "trigger_task")
        params = trigger["function"]["parameters"]
        assert "task_id" in params["properties"]
        assert "payload" in params["properties"]
        assert "task_id" in params["required"]


class TestAnthropicAdapter:
    def test_returns_list_of_dicts(self) -> None:
        tools = to_anthropic_tools(get_tool_definitions())
        assert isinstance(tools, list)
        assert len(tools) == 10

    def test_format_matches_anthropic_spec(self) -> None:
        tools = to_anthropic_tools(get_tool_definitions())
        for tool in tools:
            assert "name" in tool
            assert "description" in tool
            assert "input_schema" in tool
            schema = tool["input_schema"]
            assert schema["type"] == "object"
            assert "properties" in schema

    def test_no_refs_in_input_schema(self) -> None:
        tools = to_anthropic_tools(get_tool_definitions())
        for tool in tools:
            schema_str = json.dumps(tool["input_schema"])
            assert "$ref" not in schema_str
            assert "$defs" not in schema_str

    def test_no_titles_in_input_schema(self) -> None:
        tools = to_anthropic_tools(get_tool_definitions())
        for tool in tools:
            assert "title" not in tool["input_schema"]
