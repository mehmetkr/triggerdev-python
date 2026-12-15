"""Tests for async Query resource."""

from __future__ import annotations

import json
from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev.types.query import (
    ExecuteQueryCsvResponse,
    ExecuteQueryJsonResponse,
    QuerySchemaResponse,
)

JSON_RESPONSE: dict[str, Any] = {"format": "json", "results": [{"run_id": "run_1", "status": "COMPLETED"}]}
CSV_RESPONSE: dict[str, Any] = {"format": "csv", "results": "run_id,status\nrun_1,COMPLETED"}
SCHEMA_RESPONSE: dict[str, Any] = {"tables": [{"name": "runs"}]}


class TestAsyncQueryExecute:
    @respx.mock
    async def test_execute_json(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query").mock(
            return_value=httpx2.Response(200, json=JSON_RESPONSE)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.query.execute(query="SELECT 1")
        assert isinstance(result, ExecuteQueryJsonResponse)
        assert route.called

    @respx.mock
    async def test_execute_csv(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/query").mock(return_value=httpx2.Response(200, json=CSV_RESPONSE))
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.query.execute(query="SELECT 1", response_format="csv")
        assert isinstance(result, ExecuteQueryCsvResponse)

    @respx.mock
    async def test_execute_with_from_to(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/query").mock(
            return_value=httpx2.Response(200, json=JSON_RESPONSE)
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.query.execute(
                query="SELECT 1",
                from_date="2024-01-01T00:00:00Z",
                to_date="2024-01-31T23:59:59Z",
            )
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["from"] == "2024-01-01T00:00:00Z"
        assert parsed["to"] == "2024-01-31T23:59:59Z"


class TestAsyncQuerySchema:
    @respx.mock
    async def test_schema(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/query/schema").mock(
            return_value=httpx2.Response(200, json=SCHEMA_RESPONSE)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.query.schema()
        assert isinstance(result, QuerySchemaResponse)
        assert route.called
