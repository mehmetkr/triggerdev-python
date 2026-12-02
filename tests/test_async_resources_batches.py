"""Tests for async Batches resource."""

from __future__ import annotations

from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev.types.batches import BatchObject, BatchResultsResponse

BATCH_JSON: dict[str, Any] = {
    "id": "batch_1234",
    "idempotencyKey": "key-1",
    "status": "PENDING",
    "createdAt": "2024-01-01T00:00:00Z",
    "runtimeEnvironmentId": "env_1",
}

BATCH_RESULTS_JSON: dict[str, Any] = {
    "items": [
        {
            "ok": True,
            "id": "run_1",
            "taskIdentifier": "my-task",
            "output": "{}",
        }
    ]
}


class TestAsyncBatchesRetrieve:
    @respx.mock
    async def test_retrieve(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/batches/batch_1234").mock(
            return_value=httpx2.Response(200, json=BATCH_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.batches.retrieve("batch_1234")
        assert isinstance(result, BatchObject)
        assert result.id == "batch_1234"


class TestAsyncBatchesResults:
    @respx.mock
    async def test_results(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/batches/batch_1234/results").mock(
            return_value=httpx2.Response(200, json=BATCH_RESULTS_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.batches.results("batch_1234")
        assert isinstance(result, BatchResultsResponse)
        assert result.items is not None
        assert len(result.items) == 1
