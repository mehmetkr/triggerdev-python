"""Schema post-processing for LLM consumption.

Pydantic's model_json_schema() produces $defs/$ref for nested types,
anyOf for nullable fields, and titles on every property. This module
cleans those artifacts into flat, LLM-friendly JSON Schema.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    from pydantic import BaseModel


def clean_schema(model: type[BaseModel]) -> dict[str, Any]:
    """Generate a clean JSON Schema from a Pydantic model."""
    raw = model.model_json_schema()
    defs = raw.pop("$defs", {})
    return _resolve(raw, defs)


def _resolve(node: dict[str, Any], defs: dict[str, Any]) -> dict[str, Any]:
    if "$ref" in node:
        ref_name: str = node["$ref"].rsplit("/", 1)[-1]
        resolved = dict(defs[ref_name])
        resolved.pop("title", None)
        return _resolve(resolved, defs)

    result: dict[str, Any] = {}
    for key, value in node.items():
        if key == "title":
            continue
        if key == "anyOf":
            simplified = _simplify_any_of(value, defs)
            if simplified is not None:
                result.update(simplified)
                continue
        if key == "properties":
            props: dict[str, Any] = value
            resolved_props: dict[str, Any] = {}
            for k, v in props.items():
                v_dict: dict[str, Any] = v
                resolved_props[k] = _resolve(v_dict, defs) if isinstance(v, dict) else v
            result[key] = resolved_props
            continue
        if isinstance(value, dict):
            result[key] = _resolve(cast("dict[str, Any]", value), defs)
        elif isinstance(value, list):
            resolved_list: list[Any] = []
            for item in value:  # pyright: ignore[reportUnknownVariableType]
                if isinstance(item, dict):
                    resolved_list.append(_resolve(cast("dict[str, Any]", item), defs))
                else:
                    resolved_list.append(item)
            result[key] = resolved_list
        else:
            result[key] = value
    return result


def _simplify_any_of(
    variants: list[dict[str, Any]],
    defs: dict[str, Any],
) -> dict[str, Any] | None:
    """Simplify anyOf[type, null] to just the type with nullable behavior."""
    non_null = [v for v in variants if v != {"type": "null"}]
    if len(non_null) == 1 and len(variants) == 2:
        resolved = _resolve(non_null[0], defs)
        resolved.pop("title", None)
        return resolved
    return None
