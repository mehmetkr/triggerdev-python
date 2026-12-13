"""Tests for envvar Pydantic models.

Verifies JSON roundtrip, alias resolution, required vs optional,
request body serialization, error response handling, and public API exports.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from triggerdev.types.envvars import (
    EnvVar,
    EnvVarValue,
    InvalidEnvVarsRequestResponse,
    SucceedResponse,
    UploadEnvVarsRequestBody,
)


class TestEnvVar:
    def test_full_roundtrip(self) -> None:
        data = {"name": "SLACK_API_KEY", "value": "slack_123456"}
        obj = EnvVar.model_validate(data)
        assert obj.name == "SLACK_API_KEY"
        assert obj.value == "slack_123456"
        dumped = obj.model_dump(by_alias=True)
        assert dumped == {"name": "SLACK_API_KEY", "value": "slack_123456"}

    def test_name_required(self) -> None:
        with pytest.raises(ValidationError):
            EnvVar.model_validate({"value": "v"})

    def test_value_required(self) -> None:
        with pytest.raises(ValidationError):
            EnvVar.model_validate({"name": "N"})

    def test_both_required(self) -> None:
        with pytest.raises(ValidationError):
            EnvVar.model_validate({})

    def test_empty_value_allowed(self) -> None:
        obj = EnvVar.model_validate({"name": "KEY", "value": ""})
        assert obj.value == ""

    def test_constructor(self) -> None:
        obj = EnvVar(name="DB_URL", value="postgres://localhost")
        assert obj.name == "DB_URL"
        assert obj.value == "postgres://localhost"


class TestEnvVarValue:
    def test_full_roundtrip(self) -> None:
        data = {"value": "secret_123"}
        obj = EnvVarValue.model_validate(data)
        assert obj.value == "secret_123"
        dumped = obj.model_dump(by_alias=True)
        assert dumped == {"value": "secret_123"}

    def test_value_required(self) -> None:
        with pytest.raises(ValidationError):
            EnvVarValue.model_validate({})

    def test_empty_value_allowed(self) -> None:
        obj = EnvVarValue.model_validate({"value": ""})
        assert obj.value == ""

    def test_constructor(self) -> None:
        obj = EnvVarValue(value="new_secret")
        assert obj.value == "new_secret"


class TestSucceedResponse:
    def test_success_true(self) -> None:
        obj = SucceedResponse.model_validate({"success": True})
        assert obj.success is True

    def test_success_false(self) -> None:
        obj = SucceedResponse.model_validate({"success": False})
        assert obj.success is False

    def test_success_required(self) -> None:
        with pytest.raises(ValidationError):
            SucceedResponse.model_validate({})

    def test_roundtrip(self) -> None:
        obj = SucceedResponse.model_validate({"success": True})
        dumped = obj.model_dump(by_alias=True)
        assert dumped == {"success": True}


class TestUploadEnvVarsRequestBody:
    def test_full_roundtrip(self) -> None:
        data = {
            "variables": [
                {"name": "KEY_1", "value": "val_1"},
                {"name": "KEY_2", "value": "val_2"},
            ],
            "override": True,
        }
        obj = UploadEnvVarsRequestBody.model_validate(data)
        assert len(obj.variables) == 2
        assert obj.variables[0].name == "KEY_1"
        assert obj.variables[1].value == "val_2"
        assert obj.override is True

    def test_variables_required(self) -> None:
        with pytest.raises(ValidationError):
            UploadEnvVarsRequestBody.model_validate({})

    def test_override_optional(self) -> None:
        data = {"variables": [{"name": "K", "value": "V"}]}
        obj = UploadEnvVarsRequestBody.model_validate(data)
        assert obj.variables[0].name == "K"
        assert obj.override is None

    def test_override_false(self) -> None:
        data = {"variables": [{"name": "K", "value": "V"}], "override": False}
        obj = UploadEnvVarsRequestBody.model_validate(data)
        assert obj.override is False

    def test_empty_variables_list(self) -> None:
        obj = UploadEnvVarsRequestBody.model_validate({"variables": []})
        assert obj.variables == []

    def test_nested_envvar_validation(self) -> None:
        with pytest.raises(ValidationError):
            UploadEnvVarsRequestBody.model_validate({"variables": [{"name": "K"}]})

    def test_serialization(self) -> None:
        obj = UploadEnvVarsRequestBody(variables=[EnvVar(name="A", value="B")], override=True)
        dumped = obj.model_dump(by_alias=True)
        assert dumped["variables"] == [{"name": "A", "value": "B"}]
        assert dumped["override"] is True


class TestInvalidEnvVarsRequestResponse:
    def test_full_roundtrip(self) -> None:
        data = {
            "error": "Validation failed",
            "issues": [{"code": "invalid", "path": "name"}],
            "variableErrors": [{"name": "KEY", "message": "already exists"}],
        }
        obj = InvalidEnvVarsRequestResponse.model_validate(data)
        assert obj.error == "Validation failed"
        assert obj.issues is not None
        assert len(obj.issues) == 1
        assert obj.issues[0]["code"] == "invalid"
        assert obj.variable_errors is not None
        assert len(obj.variable_errors) == 1
        assert obj.variable_errors[0]["name"] == "KEY"

    def test_all_optional(self) -> None:
        obj = InvalidEnvVarsRequestResponse.model_validate({})
        assert obj.error is None
        assert obj.issues is None
        assert obj.variable_errors is None

    def test_alias_roundtrip(self) -> None:
        obj = InvalidEnvVarsRequestResponse.model_validate({"variableErrors": []})
        dumped = obj.model_dump(by_alias=True)
        assert "variableErrors" in dumped

    def test_snake_case_accepted(self) -> None:
        obj = InvalidEnvVarsRequestResponse(variable_errors=[{"msg": "err"}])
        assert obj.variable_errors is not None
        assert obj.variable_errors[0]["msg"] == "err"

    def test_untyped_objects(self) -> None:
        data = {
            "issues": [{"nested": {"deep": True}}, {"flat": 42}],
            "variableErrors": [{"complex": [1, 2, 3]}],
        }
        obj = InvalidEnvVarsRequestResponse.model_validate(data)
        assert obj.issues is not None
        assert obj.issues[0]["nested"] == {"deep": True}
        assert obj.issues[1]["flat"] == 42
        assert obj.variable_errors is not None
        assert obj.variable_errors[0]["complex"] == [1, 2, 3]


class TestPublicApi:
    def test_all_exports(self) -> None:
        import triggerdev.types.envvars as mod

        expected = {
            "EnvVar",
            "EnvVarValue",
            "InvalidEnvVarsRequestResponse",
            "SucceedResponse",
            "UploadEnvVarsRequestBody",
        }
        assert set(mod.__all__) == expected
        assert len(mod.__all__) == 5

    def test_all_sorted(self) -> None:
        import triggerdev.types.envvars as mod

        assert mod.__all__ == sorted(mod.__all__)
