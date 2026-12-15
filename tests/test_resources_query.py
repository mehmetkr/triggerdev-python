"""Tests for the Query resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import httpx2
import respx

from triggerdev.types.query import (
    ExecuteQueryCsvResponse,
    ExecuteQueryJsonResponse,
    QuerySchemaResponse,
)

if TYPE_CHECKING:
    from triggerdev import Client

JSON_RESPONSE: dict[str, Any] = {"format": "json", "results": [{"run_id": "run_1", "status": "COMPLETED"}]}
CSV_RESPONSE: dict[str, Any] = {"format": "csv", "results": "run_id,status\nrun_1,COMPLETED"}
SCHEMA_RESPONSE: dict[str, Any] = {
    "tables": [
        {
            "name": "runs",
            "description": "Run data",
            "timeColumn": "triggered_at",
            "columns": [
                {
                    "name": "run_id",
                    "type": "String",
                    "description": "The run ID",
                    "coreColumn": True,
                }
            ],
        }
    ]
}


class TestQueryExecute:
    @respx.mock
    def test_execute_json(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query").mock(
            return_value=httpx2.Response(200, json=JSON_RESPONSE)
        )
        result = client.query.execute(query="SELECT run_id, status FROM runs LIMIT 10")
        assert isinstance(result, ExecuteQueryJsonResponse)
        assert result.format == "json"
        assert result.results == [{"run_id": "run_1", "status": "COMPLETED"}]
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["query"] == "SELECT run_id, status FROM runs LIMIT 10"

    @respx.mock
    def test_execute_csv(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query").mock(
            return_value=httpx2.Response(200, json=CSV_RESPONSE)
        )
        result = client.query.execute(query="SELECT * FROM runs", response_format="csv")
        assert isinstance(result, ExecuteQueryCsvResponse)
        assert result.format == "csv"
        assert isinstance(result.results, str)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["format"] == "csv"

    @respx.mock
    def test_execute_with_all_params(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query").mock(
            return_value=httpx2.Response(200, json=JSON_RESPONSE)
        )
        client.query.execute(
            query="SELECT * FROM runs",
            scope="project",
            period="7d",
            response_format="json",
        )
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["scope"] == "project"
        assert parsed["period"] == "7d"
        assert parsed["format"] == "json"

    @respx.mock
    def test_execute_with_from_to(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query").mock(
            return_value=httpx2.Response(200, json=JSON_RESPONSE)
        )
        client.query.execute(
            query="SELECT * FROM runs",
            from_date="2024-01-01T00:00:00Z",
            to_date="2024-01-31T23:59:59Z",
        )
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["from"] == "2024-01-01T00:00:00Z"
        assert parsed["to"] == "2024-01-31T23:59:59Z"

    @respx.mock
    def test_execute_omits_none_params(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query").mock(
            return_value=httpx2.Response(200, json=JSON_RESPONSE)
        )
        client.query.execute(query="SELECT 1")
        parsed = json.loads(route.calls[0].request.content)
        assert parsed == {"query": "SELECT 1"}


class TestQuerySchema:
    @respx.mock
    def test_schema(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/query/schema").mock(
            return_value=httpx2.Response(200, json=SCHEMA_RESPONSE)
        )
        result = client.query.schema()
        assert isinstance(result, QuerySchemaResponse)
        assert result.tables is not None
        assert len(result.tables) == 1
        assert result.tables[0].name == "runs"
        assert result.tables[0].time_column == "triggered_at"
        assert result.tables[0].columns is not None
        assert result.tables[0].columns[0].core_column is True
        assert route.called

    @respx.mock
    def test_schema_empty_tables(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/query/schema").mock(
            return_value=httpx2.Response(200, json={"tables": []})
        )
        result = client.query.schema()
        assert result.tables == []
