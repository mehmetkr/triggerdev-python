"""Batches resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import httpx2

from triggerdev._base_client import AsyncAPIResource, SyncAPIResource
from triggerdev._url import quote
from triggerdev.types.batches import (
    BatchObject,
    BatchResultsResponse,
)


class Batches(SyncAPIResource):
    """Methods for retrieving batch status and results."""

    def retrieve(
        self,
        batch_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> BatchObject:
        """Retrieve a batch by ID.

        Args:
            batch_id: The batch identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The batch object.
        """
        return self._request(
            "GET",
            f"/api/v1/batches/{quote(batch_id)}",
            cast_to=BatchObject,
            timeout=timeout,
        )

    def results(
        self,
        batch_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> BatchResultsResponse:
        """Retrieve the results of a batch.

        Args:
            batch_id: The batch identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The batch results.
        """
        return self._request(
            "GET",
            f"/api/v1/batches/{quote(batch_id)}/results",
            cast_to=BatchResultsResponse,
            timeout=timeout,
        )


class AsyncBatches(AsyncAPIResource):
    """Async methods for retrieving batch status and results."""

    async def retrieve(
        self,
        batch_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> BatchObject:
        """Retrieve a batch by ID.

        Args:
            batch_id: The batch identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The batch object.
        """
        return await self._request(
            "GET",
            f"/api/v1/batches/{quote(batch_id)}",
            cast_to=BatchObject,
            timeout=timeout,
        )

    async def results(
        self,
        batch_id: str,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> BatchResultsResponse:
        """Retrieve the results of a batch.

        Args:
            batch_id: The batch identifier.
            timeout: Override the client-level timeout for this request.

        Returns:
            The batch results.
        """
        return await self._request(
            "GET",
            f"/api/v1/batches/{quote(batch_id)}/results",
            cast_to=BatchResultsResponse,
            timeout=timeout,
        )
