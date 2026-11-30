"""Internal base model for all Trigger.dev API types."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

__all__ = ["_ApiModel"]


class _ApiModel(BaseModel):
    """Base for all Trigger.dev API models."""

    model_config = ConfigDict(populate_by_name=True)
