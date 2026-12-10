"""Executor: binds tool definitions to a Client and dispatches calls."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

if TYPE_CHECKING:
    from collections.abc import Callable

if TYPE_CHECKING:
    from triggerdev._client import Client

_MAX_RESPONSE_CHARS = 4096
_MAX_PAGINATED_ITEMS = 5


def _serialize_response(result: object) -> str:
    """Serialize a tool response for LLM consumption."""
    if result is None:
        return json.dumps("Success")

    data: list[Any] | None = getattr(result, "data", None)
    if isinstance(data, list):
        items: list[Any] = data[:_MAX_PAGINATED_ITEMS]
        serialized: list[Any] = [
            item.model_dump(mode="json") if isinstance(item, BaseModel) else item for item in items
        ]
        total = len(data)
        payload: dict[str, Any] = {"items": serialized}
        if total > _MAX_PAGINATED_ITEMS:
            payload["truncated"] = True
            payload["total_available"] = total
        text = json.dumps(payload, default=str)
    elif isinstance(result, BaseModel):
        text = result.model_dump_json()
    else:
        text = json.dumps(result, default=str)

    if len(text) > _MAX_RESPONSE_CHARS:
        return text[:_MAX_RESPONSE_CHARS] + "...[truncated]"
    return text


def create_tool_executor(client: Client) -> dict[str, Callable[..., str]]:
    """Create executor functions bound to a Client instance."""

    def _trigger_task(params: dict[str, Any]) -> str:
        try:
            result = client.tasks.trigger(
                params["task_id"],
                payload=params.get("payload"),
            )
            return _serialize_response(result)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _batch_trigger_task(params: dict[str, Any]) -> str:
        try:
            result = client.tasks.batch_trigger(
                params["task_id"],
                items=params["items"],
            )
            return _serialize_response(result)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _list_runs(params: dict[str, Any]) -> str:
        try:
            result = client.runs.list(
                status=params.get("status"),
                task_identifier=params.get("task_identifier"),
                tag=params.get("tag"),
                page_size=params.get("page_size"),
            )
            return _serialize_response(result)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _get_run(params: dict[str, Any]) -> str:
        try:
            result = client.runs.retrieve(params["run_id"])
            return _serialize_response(result)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _get_run_result(params: dict[str, Any]) -> str:
        try:
            result = client.runs.result(params["run_id"])
            return _serialize_response(result)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _cancel_run(params: dict[str, Any]) -> str:
        try:
            result = client.runs.cancel(params["run_id"])
            return _serialize_response(result)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _replay_run(params: dict[str, Any]) -> str:
        try:
            result = client.runs.replay(params["run_id"])
            return _serialize_response(result)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _list_schedules(params: dict[str, Any]) -> str:
        try:
            result = client.schedules.list(
                per_page=params.get("per_page"),
            )
            return _serialize_response(result)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _create_schedule(params: dict[str, Any]) -> str:
        try:
            result = client.schedules.create(
                task=params["task"],
                cron=params["cron"],
                deduplication_key=params["deduplication_key"],
                external_id=params.get("external_id"),
            )
            return _serialize_response(result)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    def _delete_schedule(params: dict[str, Any]) -> str:
        try:
            client.schedules.delete(params["schedule_id"])
            return _serialize_response(None)
        except Exception as exc:
            return json.dumps({"error": str(exc)})

    return {
        "trigger_task": _trigger_task,
        "batch_trigger_task": _batch_trigger_task,
        "list_runs": _list_runs,
        "get_run": _get_run,
        "get_run_result": _get_run_result,
        "cancel_run": _cancel_run,
        "replay_run": _replay_run,
        "list_schedules": _list_schedules,
        "create_schedule": _create_schedule,
        "delete_schedule": _delete_schedule,
    }
