"""Core tool definitions and registry."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

    from pydantic import BaseModel

from triggerdev.tools._descriptions import TOOL_DESCRIPTIONS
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

_NAME_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def _noop(params: dict[str, Any]) -> None:
    raise NotImplementedError("Tool must be bound to a client via create_tool_executor")


@dataclass(frozen=True)
class ToolDefinition:
    """A single tool definition for AI agent consumption."""

    name: str
    description: str
    parameters_schema: type[BaseModel]
    is_read_only: bool
    execute: Callable[..., Any]

    def __post_init__(self) -> None:
        if not _NAME_RE.match(self.name):
            msg = f"Tool name must match {_NAME_RE.pattern}: {self.name!r}"
            raise ValueError(msg)


_TOOL_REGISTRY: list[tuple[str, type[BaseModel], bool]] = [
    ("trigger_task", TriggerTaskParams, False),
    ("batch_trigger_task", BatchTriggerTaskParams, False),
    ("list_runs", ListRunsParams, True),
    ("get_run", GetRunParams, True),
    ("get_run_result", GetRunResultParams, True),
    ("cancel_run", CancelRunParams, False),
    ("replay_run", ReplayRunParams, False),
    ("list_schedules", ListSchedulesParams, True),
    ("create_schedule", CreateScheduleParams, False),
    ("delete_schedule", DeleteScheduleParams, False),
]


def get_tool_definitions() -> list[ToolDefinition]:
    """Return the 10 curated tool definitions (unbound)."""
    return [
        ToolDefinition(
            name=name,
            description=TOOL_DESCRIPTIONS[name],
            parameters_schema=schema,
            is_read_only=read_only,
            execute=_noop,
        )
        for name, schema, read_only in _TOOL_REGISTRY
    ]
