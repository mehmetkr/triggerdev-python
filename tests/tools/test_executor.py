"""Tests for triggerdev.tools._executor."""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

from triggerdev.tools._executor import create_tool_executor


class _FakePage:
    def __init__(self, data: list[Any]) -> None:
        self.data = data


class _FakeClient:
    """Mimics the Client resource tree."""

    def __init__(self) -> None:
        self.tasks = MagicMock()
        self.runs = MagicMock()
        self.schedules = MagicMock()


class TestCreateToolExecutor:
    def test_returns_dict_of_all_10_tools(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        assert len(executors) == 10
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
        assert set(executors.keys()) == expected

    def test_trigger_task_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        executors["trigger_task"]({"task_id": "my-task", "payload": {"url": "x"}})
        client.tasks.trigger.assert_called_once_with(
            "my-task",
            payload={"url": "x"},
        )

    def test_trigger_task_default_payload(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        executors["trigger_task"]({"task_id": "my-task"})
        client.tasks.trigger.assert_called_once_with(
            "my-task",
            payload=None,
        )

    def test_batch_trigger_task_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        items = [{"payload": {"a": 1}}, {"payload": {"b": 2}}]
        executors["batch_trigger_task"]({"task_id": "t", "items": items})
        client.tasks.batch_trigger.assert_called_once_with("t", items=items)

    def test_list_runs_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        client.runs.list.return_value = _FakePage(data=[])
        executors["list_runs"]({"status": ["COMPLETED"], "task_identifier": ["t1"], "page_size": 10})
        client.runs.list.assert_called_once_with(
            status=["COMPLETED"],
            task_identifier=["t1"],
            tag=None,
            page_size=10,
        )

    def test_list_runs_all_optional(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        client.runs.list.return_value = _FakePage(data=[])
        executors["list_runs"]({})
        client.runs.list.assert_called_once_with(
            status=None,
            task_identifier=None,
            tag=None,
            page_size=None,
        )

    def test_get_run_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        executors["get_run"]({"run_id": "run_123"})
        client.runs.retrieve.assert_called_once_with("run_123")

    def test_get_run_result_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        executors["get_run_result"]({"run_id": "run_123"})
        client.runs.result.assert_called_once_with("run_123")

    def test_cancel_run_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        executors["cancel_run"]({"run_id": "run_123"})
        client.runs.cancel.assert_called_once_with("run_123")

    def test_replay_run_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        executors["replay_run"]({"run_id": "run_123"})
        client.runs.replay.assert_called_once_with("run_123")

    def test_list_schedules_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        client.schedules.list.return_value = _FakePage(data=[])
        executors["list_schedules"]({"per_page": 5})
        client.schedules.list.assert_called_once_with(per_page=5)

    def test_create_schedule_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        executors["create_schedule"](
            {
                "task": "my-task",
                "cron": "0 * * * *",
                "deduplication_key": "my-task:hourly",
                "external_id": "ext-1",
            }
        )
        client.schedules.create.assert_called_once_with(
            task="my-task",
            cron="0 * * * *",
            deduplication_key="my-task:hourly",
            external_id="ext-1",
        )

    def test_create_schedule_optional_external_id(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        executors["create_schedule"](
            {
                "task": "my-task",
                "cron": "0 * * * *",
                "deduplication_key": "my-task:hourly",
            }
        )
        client.schedules.create.assert_called_once_with(
            task="my-task",
            cron="0 * * * *",
            deduplication_key="my-task:hourly",
            external_id=None,
        )

    def test_delete_schedule_calls_client(self) -> None:
        client = _FakeClient()
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        executors["delete_schedule"]({"schedule_id": "sched_123"})
        client.schedules.delete.assert_called_once_with("sched_123")


class TestResponseSerialization:
    def test_serializes_pydantic_model(self) -> None:
        from pydantic import BaseModel

        class _Resp(BaseModel):
            id: str
            status: str

        client = _FakeClient()
        client.runs.retrieve.return_value = _Resp(id="run_1", status="COMPLETED")
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        result = executors["get_run"]({"run_id": "run_1"})
        assert isinstance(result, str)
        assert "run_1" in result
        assert "COMPLETED" in result

    def test_serializes_paginated_response(self) -> None:
        client = _FakeClient()
        page = _FakePage(data=[{"id": "r1"}, {"id": "r2"}])
        client.runs.list.return_value = page
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        result = executors["list_runs"]({})
        assert isinstance(result, str)
        assert "r1" in result

    def test_none_response_returns_success(self) -> None:
        client = _FakeClient()
        client.schedules.delete.return_value = None
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        result = executors["delete_schedule"]({"schedule_id": "s1"})
        assert result == '"Success"'

    def test_truncates_long_response(self) -> None:
        from pydantic import BaseModel

        class _BigResp(BaseModel):
            data: str

        client = _FakeClient()
        client.runs.retrieve.return_value = _BigResp(data="x" * 10000)
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        result = executors["get_run"]({"run_id": "run_1"})
        assert len(result) <= 4096 + 50

    def test_caps_paginated_items(self) -> None:
        client = _FakeClient()
        items = [{"id": f"r{i}"} for i in range(20)]
        page = _FakePage(data=items)
        client.runs.list.return_value = page
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        result = executors["list_runs"]({})
        assert isinstance(result, str)
        assert "r0" in result
        assert "r19" not in result

    def test_error_returns_error_string(self) -> None:
        client = _FakeClient()
        client.runs.retrieve.side_effect = RuntimeError("network failure")
        executors = create_tool_executor(client)  # type: ignore[arg-type]
        result = executors["get_run"]({"run_id": "run_1"})
        assert isinstance(result, str)
        assert "network failure" in result
