"""Batches resource client."""

from __future__ import annotations

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev.types.batches import (
    BatchObject,
    BatchResultsResponse,
)


class Batches(SyncAPIResource):
    """Methods for retrieving batch status and results."""

    def retrieve(self, batch_id: str) -> BatchObject:
        return self._request(
            "GET",
            f"/api/v1/batches/{batch_id}",
            cast_to=BatchObject,
        )

    def results(self, batch_id: str) -> BatchResultsResponse:
        return self._request(
            "GET",
            f"/api/v1/batches/{batch_id}/results",
            cast_to=BatchResultsResponse,
        )


class AsyncBatches(AsyncAPIResource):
    """Async methods for retrieving batch status and results."""

    async def retrieve(self, batch_id: str) -> BatchObject:
        return await self._request(
            "GET",
            f"/api/v1/batches/{batch_id}",
            cast_to=BatchObject,
        )

    async def results(self, batch_id: str) -> BatchResultsResponse:
        return await self._request(
            "GET",
            f"/api/v1/batches/{batch_id}/results",
            cast_to=BatchResultsResponse,
        )
