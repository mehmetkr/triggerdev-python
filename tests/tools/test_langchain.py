"""Tests for triggerdev.tools.langchain adapter."""

from __future__ import annotations

import pytest

langchain_core = pytest.importorskip("langchain_core")

from triggerdev.tools._core import get_tool_definitions  # noqa: E402
from triggerdev.tools.langchain import to_langchain_tools  # noqa: E402


def _stub_executors() -> dict[str, object]:
    definitions = get_tool_definitions()
    return {d.name: lambda params, _n=d.name: f'{{"tool": "{_n}"}}' for d in definitions}


class TestLangChainAdapter:
    def test_returns_structured_tools(self) -> None:
        from langchain_core.tools import StructuredTool

        tools = to_langchain_tools(get_tool_definitions(), _stub_executors())  # type: ignore[arg-type]
        assert len(tools) == 10
        for tool in tools:
            assert isinstance(tool, StructuredTool)

    def test_tool_names_match(self) -> None:
        tools = to_langchain_tools(get_tool_definitions(), _stub_executors())  # type: ignore[arg-type]
        names = {t.name for t in tools}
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

    def test_tool_has_description(self) -> None:
        tools = to_langchain_tools(get_tool_definitions(), _stub_executors())  # type: ignore[arg-type]
        for tool in tools:
            assert tool.description
            assert len(tool.description) > 20

    def test_tool_has_args_schema(self) -> None:
        tools = to_langchain_tools(get_tool_definitions(), _stub_executors())  # type: ignore[arg-type]
        for tool in tools:
            assert tool.args_schema is not None

    def test_tool_invocation(self) -> None:
        tools = to_langchain_tools(get_tool_definitions(), _stub_executors())  # type: ignore[arg-type]
        trigger = next(t for t in tools if t.name == "trigger_task")
        result = trigger.invoke({"task_id": "my-task", "payload": {"url": "x"}})
        assert isinstance(result, str)

    def test_handle_tool_error_enabled(self) -> None:
        tools = to_langchain_tools(get_tool_definitions(), _stub_executors())  # type: ignore[arg-type]
        for tool in tools:
            assert tool.handle_tool_error is True
