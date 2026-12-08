"""Batches resource client."""

from __future__ import annotations

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._url import quote
from triggerdev.types.batches import (
    BatchObject,
    BatchResultsResponse,
)


class Batches(SyncAPIResource):
    """Methods for retrieving batch status and results."""

    def retrieve(self, batch_id: str) -> BatchObject:
        """Retrieve a batch by ID.

        Args:
            batch_id: The batch identifier.

        Returns:
            The batch object.
        """
        return self._request(
            "GET",
            f"/api/v1/batches/{quote(batch_id)}",
            cast_to=BatchObject,
        )

    def results(self, batch_id: str) -> BatchResultsResponse:
        """Retrieve the results of a batch.

        Args:
            batch_id: The batch identifier.

        Returns:
            The batch results.
        """
        return self._request(
            "GET",
            f"/api/v1/batches/{quote(batch_id)}/results",
            cast_to=BatchResultsResponse,
        )


class AsyncBatches(AsyncAPIResource):
    """Async methods for retrieving batch status and results."""

    async def retrieve(self, batch_id: str) -> BatchObject:
        """Retrieve a batch by ID.

        Args:
            batch_id: The batch identifier.

        Returns:
            The batch object.
        """
        return await self._request(
            "GET",
            f"/api/v1/batches/{quote(batch_id)}",
            cast_to=BatchObject,
        )

    async def results(self, batch_id: str) -> BatchResultsResponse:
        """Retrieve the results of a batch.

        Args:
            batch_id: The batch identifier.

        Returns:
            The batch results.
        """
        return await self._request(
            "GET",
            f"/api/v1/batches/{quote(batch_id)}/results",
            cast_to=BatchResultsResponse,
        )
