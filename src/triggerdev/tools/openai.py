"""OpenAI function-calling adapter.

No external dependencies required.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from triggerdev.tools._schema import clean_schema

if TYPE_CHECKING:
    from triggerdev.tools._core import ToolDefinition


def to_openai_tools(
    definitions: list[ToolDefinition],
) -> list[dict[str, Any]]:
    """Convert tool definitions to OpenAI function-calling format."""
    return [
        {
            "type": "function",
            "function": {
                "name": defn.name,
                "description": defn.description,
                "parameters": clean_schema(defn.parameters_schema),
            },
        }
        for defn in definitions
    ]
