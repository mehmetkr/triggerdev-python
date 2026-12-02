"""Tests for the Batches resource."""

from __future__ import annotations

from typing import TYPE_CHECKING

import httpx2
import pytest
import respx

from triggerdev._exceptions import NotFoundError
from triggerdev.types.batches import (
    BatchObject,
    BatchResultsResponse,
)

if TYPE_CHECKING:
    from triggerdev import Client

BATCH_JSON = {
    "id": "batch_1234",
    "idempotencyKey": "key-1",
    "status": "PENDING",
    "createdAt": "2024-01-01T00:00:00Z",
    "runtimeEnvironmentId": "env_1",
}

BATCH_RESULTS_JSON = {
    "items": [
        {
            "ok": True,
            "id": "run_1",
            "taskIdentifier": "my-task",
            "output": "{}",
        }
    ]
}


class TestBatchesRetrieve:
    @respx.mock
    def test_retrieve(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/batches/batch_1234").mock(
            return_value=httpx2.Response(200, json=BATCH_JSON)
        )
        result = client.batches.retrieve("batch_1234")
        assert isinstance(result, BatchObject)
        assert result.id == "batch_1234"

    @respx.mock
    def test_retrieve_not_found(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/batches/batch_bad").mock(
            return_value=httpx2.Response(404, json={"error": "Resource not found"})
        )
        with pytest.raises(NotFoundError):
            client.batches.retrieve("batch_bad")


class TestBatchesResults:
    @respx.mock
    def test_results(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/batches/batch_1234/results").mock(
            return_value=httpx2.Response(200, json=BATCH_RESULTS_JSON)
        )
        result = client.batches.results("batch_1234")
        assert isinstance(result, BatchResultsResponse)
        assert result.items is not None
        assert len(result.items) == 1
        assert result.items[0].id == "run_1"
        assert route.called
