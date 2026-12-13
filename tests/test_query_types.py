"""Tests for query execution and schema types.

Covers: ExecuteQueryRequestBody, ExecuteQueryJsonResponse,
ExecuteQueryCsvResponse, ExecuteQueryResponse (discriminated union),
QuerySchemaColumn, QuerySchemaTable, QuerySchemaResponse.
"""

from __future__ import annotations

import pytest
from pydantic import TypeAdapter, ValidationError

from triggerdev.types.query import (
    ExecuteQueryCsvResponse,
    ExecuteQueryJsonResponse,
    ExecuteQueryRequestBody,
    ExecuteQueryResponse,
    QuerySchemaColumn,
    QuerySchemaResponse,
    QuerySchemaTable,
)

# ---------------------------------------------------------------------------
# ExecuteQueryRequestBody
# ---------------------------------------------------------------------------


class TestExecuteQueryRequestBody:
    def test_full_roundtrip(self) -> None:
        data = {
            "query": "SELECT count() FROM runs",
            "scope": "project",
            "period": "7d",
            "format": "json",
        }
        obj = ExecuteQueryRequestBody.model_validate(data)
        assert obj.query == "SELECT count() FROM runs"
        assert obj.scope == "project"
        assert obj.period == "7d"
        assert obj.format == "json"

    def test_query_required(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteQueryRequestBody.model_validate({})

    def test_minimal(self) -> None:
        obj = ExecuteQueryRequestBody.model_validate({"query": "SELECT 1"})
        assert obj.scope is None
        assert obj.period is None
        assert obj.from_ is None
        assert obj.to is None
        assert obj.format is None

    def test_from_alias(self) -> None:
        data = {"query": "SELECT 1", "from": "2024-01-01T00:00:00Z"}
        obj = ExecuteQueryRequestBody.model_validate(data)
        assert obj.from_ is not None
        dumped = obj.model_dump(by_alias=True)
        assert "from" in dumped
        assert "from_" not in dumped

    def test_roundtrip_serialize(self) -> None:
        data = {
            "query": "SELECT 1",
            "scope": "environment",
            "period": "24h",
            "from": "2024-06-01T00:00:00Z",
            "to": "2024-06-02T00:00:00Z",
            "format": "csv",
        }
        obj = ExecuteQueryRequestBody.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        restored = ExecuteQueryRequestBody.model_validate(dumped)
        assert restored == obj


# ---------------------------------------------------------------------------
# ExecuteQueryJsonResponse
# ---------------------------------------------------------------------------


class TestExecuteQueryJsonResponse:
    def test_roundtrip(self) -> None:
        data = {"format": "json", "results": [{"run_id": "r1", "status": "COMPLETED"}]}
        obj = ExecuteQueryJsonResponse.model_validate(data)
        assert obj.format == "json"
        assert obj.results is not None
        assert obj.results[0]["run_id"] == "r1"

    def test_format_required(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteQueryJsonResponse.model_validate({})

    def test_results_optional(self) -> None:
        obj = ExecuteQueryJsonResponse.model_validate({"format": "json"})
        assert obj.results is None

    def test_format_literal(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteQueryJsonResponse.model_validate({"format": "csv"})


# ---------------------------------------------------------------------------
# ExecuteQueryCsvResponse
# ---------------------------------------------------------------------------


class TestExecuteQueryCsvResponse:
    def test_roundtrip(self) -> None:
        data = {"format": "csv", "results": "run_id,status\nr1,COMPLETED"}
        obj = ExecuteQueryCsvResponse.model_validate(data)
        assert obj.format == "csv"
        assert obj.results is not None
        assert "run_id" in obj.results

    def test_format_required(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteQueryCsvResponse.model_validate({})

    def test_results_optional(self) -> None:
        obj = ExecuteQueryCsvResponse.model_validate({"format": "csv"})
        assert obj.results is None

    def test_format_literal(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteQueryCsvResponse.model_validate({"format": "json"})


# ---------------------------------------------------------------------------
# ExecuteQueryResponse (discriminated union)
# ---------------------------------------------------------------------------


class TestExecuteQueryResponse:
    def test_json_discriminated(self) -> None:
        ta = TypeAdapter(ExecuteQueryResponse)
        data = {"format": "json", "results": []}
        obj = ta.validate_python(data)
        assert isinstance(obj, ExecuteQueryJsonResponse)

    def test_csv_discriminated(self) -> None:
        ta = TypeAdapter(ExecuteQueryResponse)
        data = {"format": "csv", "results": "a,b\n1,2"}
        obj = ta.validate_python(data)
        assert isinstance(obj, ExecuteQueryCsvResponse)

    def test_invalid_discriminator(self) -> None:
        ta = TypeAdapter(ExecuteQueryResponse)
        with pytest.raises(ValidationError):
            ta.validate_python({"format": "xml"})


# ---------------------------------------------------------------------------
# QuerySchemaColumn
# ---------------------------------------------------------------------------


class TestQuerySchemaColumn:
    def test_full_roundtrip(self) -> None:
        data = {
            "name": "run_id",
            "type": "String",
            "description": "The run identifier",
            "example": "run_abc123",
            "allowedValues": ["COMPLETED", "FAILED"],
            "coreColumn": True,
        }
        obj = QuerySchemaColumn.model_validate(data)
        assert obj.name == "run_id"
        assert obj.type == "String"
        assert obj.allowed_values == ["COMPLETED", "FAILED"]
        assert obj.core_column is True

    def test_all_optional(self) -> None:
        obj = QuerySchemaColumn.model_validate({})
        assert obj.name is None
        assert obj.type is None
        assert obj.description is None
        assert obj.example is None
        assert obj.allowed_values is None
        assert obj.core_column is None

    def test_alias_roundtrip(self) -> None:
        data = {"allowedValues": ["a"], "coreColumn": False}
        obj = QuerySchemaColumn.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "allowedValues" in dumped
        assert "coreColumn" in dumped
        restored = QuerySchemaColumn.model_validate(dumped)
        assert restored == obj


# ---------------------------------------------------------------------------
# QuerySchemaTable
# ---------------------------------------------------------------------------


class TestQuerySchemaTable:
    def test_full_roundtrip(self) -> None:
        data = {
            "name": "runs",
            "description": "Run data",
            "timeColumn": "createdAt",
            "columns": [{"name": "run_id", "type": "String"}],
        }
        obj = QuerySchemaTable.model_validate(data)
        assert obj.name == "runs"
        assert obj.time_column == "createdAt"
        assert obj.columns is not None
        assert len(obj.columns) == 1

    def test_all_optional(self) -> None:
        obj = QuerySchemaTable.model_validate({})
        assert obj.name is None
        assert obj.columns is None

    def test_alias_roundtrip(self) -> None:
        data = {"timeColumn": "ts"}
        obj = QuerySchemaTable.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "timeColumn" in dumped
        restored = QuerySchemaTable.model_validate(dumped)
        assert restored == obj


# ---------------------------------------------------------------------------
# QuerySchemaResponse
# ---------------------------------------------------------------------------


class TestQuerySchemaResponse:
    def test_roundtrip(self) -> None:
        data = {
            "tables": [
                {
                    "name": "runs",
                    "columns": [{"name": "run_id"}],
                }
            ]
        }
        obj = QuerySchemaResponse.model_validate(data)
        assert obj.tables is not None
        assert len(obj.tables) == 1
        assert obj.tables[0].columns is not None

    def test_all_optional(self) -> None:
        obj = QuerySchemaResponse.model_validate({})
        assert obj.tables is None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


class TestQueryPublicAPI:
    def test_all_exports_sorted(self) -> None:
        from triggerdev.types.query import __all__

        assert __all__ == sorted(__all__)

    def test_all_exports_count(self) -> None:
        from triggerdev.types.query import __all__

        assert len(__all__) == 9
