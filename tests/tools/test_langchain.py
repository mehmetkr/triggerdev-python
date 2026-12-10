"""Tests for triggerdev.tools.langchain adapter."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

langchain_core = pytest.importorskip("langchain_core")

from triggerdev.tools._core import get_tool_definitions  # noqa: E402
from triggerdev.tools._executor import create_tool_executor  # noqa: E402
from triggerdev.tools.langchain import to_langchain_tools  # noqa: E402


class _FakeClient:
    def __init__(self) -> None:
        self.tasks = MagicMock()
        self.runs = MagicMock()
        self.schedules = MagicMock()


class TestLangChainAdapter:
    def test_returns_structured_tools(self) -> None:
        from langchain_core.tools import StructuredTool

        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        tools = to_langchain_tools(get_tool_definitions(), executors)
        assert len(tools) == 10
        for tool in tools:
            assert isinstance(tool, StructuredTool)

    def test_tool_names_match(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        tools = to_langchain_tools(get_tool_definitions(), executors)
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
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        tools = to_langchain_tools(get_tool_definitions(), executors)
        for tool in tools:
            assert tool.description
            assert len(tool.description) > 20

    def test_tool_has_args_schema(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        tools = to_langchain_tools(get_tool_definitions(), executors)
        for tool in tools:
            assert tool.args_schema is not None

    def test_tool_invocation(self) -> None:
        client = _FakeClient()
        client.tasks.trigger.return_value = None
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        tools = to_langchain_tools(get_tool_definitions(), executors)
        trigger = next(t for t in tools if t.name == "trigger_task")
        result = trigger.invoke({"task_id": "my-task", "payload": {"url": "x"}})
        assert isinstance(result, str)
        client.tasks.trigger.assert_called_once()

    def test_handle_tool_error_enabled(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        tools = to_langchain_tools(get_tool_definitions(), executors)
        for tool in tools:
            assert tool.handle_tool_error is True
