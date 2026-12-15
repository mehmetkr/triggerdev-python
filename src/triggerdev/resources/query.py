"""Query execution resource client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import httpx2

from pydantic import TypeAdapter

from triggerdev._base_client import RAW, AsyncAPIResource, SyncAPIResource
from triggerdev.types.query import (
    ExecuteQueryResponse,
    QuerySchemaResponse,
)

_EXECUTE_ADAPTER: TypeAdapter[ExecuteQueryResponse] = TypeAdapter(ExecuteQueryResponse)


class Query(SyncAPIResource):
    """Methods for executing TRQL queries and retrieving the query schema."""

    def execute(
        self,
        *,
        query: str,
        scope: str | None = None,
        period: str | None = None,
        from_date: str | None = None,
        to_date: str | None = None,
        response_format: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ExecuteQueryResponse:
        """Execute a TRQL query.

        Args:
            query: The TRQL query to execute.
            scope: Data scope (environment, project, or organization).
            period: Time period shorthand (e.g. "7d", "30d"). Cannot be used with from_date/to_date.
            from_date: Start of time range as ISO 8601 timestamp. Must be used with to_date.
            to_date: End of time range as ISO 8601 timestamp. Must be used with from_date.
            response_format: Response format ("json" or "csv").
            timeout: Override the client-level timeout for this request.

        Returns:
            The query result, either JSON or CSV format.
        """
        body: dict[str, Any] = {"query": query}
        if scope is not None:
            body["scope"] = scope
        if period is not None:
            body["period"] = period
        if from_date is not None:
            body["from"] = from_date
        if to_date is not None:
            body["to"] = to_date
        if response_format is not None:
            body["format"] = response_format
        data: Any = self._request(
            "POST",
            "/api/v1/query",
            cast_to=RAW,
            body=body,
            timeout=timeout,
        )
        return _EXECUTE_ADAPTER.validate_python(data)

    def schema(
        self,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QuerySchemaResponse:
        """Get the TRQL query schema.

        Args:
            timeout: Override the client-level timeout for this request.

        Returns:
            The schema with available tables, columns, and types.
        """
        return self._request(
            "GET",
            "/api/v1/query/schema",
            cast_to=QuerySchemaResponse,
            timeout=timeout,
        )


class AsyncQuery(AsyncAPIResource):
    """Async methods for executing TRQL queries and retrieving the query schema."""

    async def execute(
        self,
        *,
        query: str,
        scope: str | None = None,
        period: str | None = None,
        from_date: str | None = None,
        to_date: str | None = None,
        response_format: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> ExecuteQueryResponse:
        """Execute a TRQL query.

        Args:
            query: The TRQL query to execute.
            scope: Data scope (environment, project, or organization).
            period: Time period shorthand (e.g. "7d", "30d"). Cannot be used with from_date/to_date.
            from_date: Start of time range as ISO 8601 timestamp. Must be used with to_date.
            to_date: End of time range as ISO 8601 timestamp. Must be used with from_date.
            response_format: Response format ("json" or "csv").
            timeout: Override the client-level timeout for this request.

        Returns:
            The query result, either JSON or CSV format.
        """
        body: dict[str, Any] = {"query": query}
        if scope is not None:
            body["scope"] = scope
        if period is not None:
            body["period"] = period
        if from_date is not None:
            body["from"] = from_date
        if to_date is not None:
            body["to"] = to_date
        if response_format is not None:
            body["format"] = response_format
        data: Any = await self._request(
            "POST",
            "/api/v1/query",
            cast_to=RAW,
            body=body,
            timeout=timeout,
        )
        return _EXECUTE_ADAPTER.validate_python(data)

    async def schema(
        self,
        *,
        timeout: float | httpx2.Timeout | None = None,
    ) -> QuerySchemaResponse:
        """Get the TRQL query schema.

        Args:
            timeout: Override the client-level timeout for this request.

        Returns:
            The schema with available tables, columns, and types.
        """
        return await self._request(
            "GET",
            "/api/v1/query/schema",
            cast_to=QuerySchemaResponse,
            timeout=timeout,
        )
