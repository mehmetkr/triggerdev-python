"""LangChain adapter.

Requires ``langchain-core>=0.3.0,<0.4`` as an optional dependency.
Imports are lazy to avoid hard dependency at import time.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

    from triggerdev.tools._core import ToolDefinition


def to_langchain_tools(
    definitions: list[ToolDefinition],
    executors: dict[str, Callable[..., str]],
) -> list[Any]:
    """Convert tool definitions to LangChain StructuredTool instances."""
    from langchain_core.tools import StructuredTool

    tools: list[Any] = []
    for defn in definitions:
        executor = executors[defn.name]

        def _make_fn(
            _exec: Callable[..., str] = executor,
        ) -> Callable[..., str]:
            def _fn(**kwargs: object) -> str:
                return _exec(kwargs)

            return _fn

        tool: Any = StructuredTool.from_function(  # pyright: ignore[reportUnknownMemberType]
            func=_make_fn(),
            name=defn.name,
            description=defn.description,
            args_schema=defn.parameters_schema,
            handle_tool_error=True,
        )
        tools.append(tool)
    return tools
