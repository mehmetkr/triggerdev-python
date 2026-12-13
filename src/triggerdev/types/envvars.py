"""Environment variable resource types."""

from __future__ import annotations

from pydantic import Field, JsonValue

from triggerdev._models import _ApiModel


class EnvVar(_ApiModel):
    """An environment variable with name and value."""

    name: str
    value: str


class EnvVarValue(_ApiModel):
    """An environment variable value (without name)."""

    value: str


class SucceedResponse(_ApiModel):
    """Success response returned by create, upload, delete, and update operations."""

    success: bool


class UploadEnvVarsRequestBody(_ApiModel):
    """Body for POST .../envvars/{env}/import."""

    variables: list[EnvVar]
    override: bool | None = None


class InvalidEnvVarsRequestResponse(_ApiModel):
    """Error response for invalid environment variable requests."""

    error: str | None = None
    issues: list[dict[str, JsonValue]] | None = None
    variable_errors: list[dict[str, JsonValue]] | None = Field(default=None, alias="variableErrors")


__all__ = [
    "EnvVar",
    "EnvVarValue",
    "InvalidEnvVarsRequestResponse",
    "SucceedResponse",
    "UploadEnvVarsRequestBody",
]
