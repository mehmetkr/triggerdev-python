"""Query execution and schema types."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import AwareDatetime, Discriminator, Field, JsonValue

from triggerdev._models import _ApiModel

QueryScope = Literal["environment", "project", "organization"]

QueryFormat = Literal["json", "csv"]


class ExecuteQueryRequestBody(_ApiModel):
    """Body for POST /api/v1/query."""

    query: str
    scope: QueryScope | None = None
    period: str | None = None
    from_: AwareDatetime | None = Field(default=None, alias="from")
    to: AwareDatetime | None = None
    format: QueryFormat | None = None


class ExecuteQueryJsonResponse(_ApiModel):
    """JSON format query response variant."""

    format: Literal["json"]
    results: list[dict[str, JsonValue]] | None = None


class ExecuteQueryCsvResponse(_ApiModel):
    """CSV format query response variant."""

    format: Literal["csv"]
    results: str | None = None


ExecuteQueryResponse = Annotated[
    ExecuteQueryJsonResponse | ExecuteQueryCsvResponse,
    Discriminator("format"),
]


class QuerySchemaColumn(_ApiModel):
    """Column in a query schema table."""

    name: str | None = None
    type: str | None = None
    description: str | None = None
    example: str | None = None
    allowed_values: list[str] | None = Field(default=None, alias="allowedValues")
    core_column: bool | None = Field(default=None, alias="coreColumn")


class QuerySchemaTable(_ApiModel):
    """Table in the query schema response."""

    name: str | None = None
    description: str | None = None
    time_column: str | None = Field(default=None, alias="timeColumn")
    columns: list[QuerySchemaColumn] | None = None


class QuerySchemaResponse(_ApiModel):
    """Response from GET /api/v1/query/schema."""

    tables: list[QuerySchemaTable] | None = None


__all__ = [
    "ExecuteQueryCsvResponse",
    "ExecuteQueryJsonResponse",
    "ExecuteQueryRequestBody",
    "ExecuteQueryResponse",
    "QueryFormat",
    "QuerySchemaColumn",
    "QuerySchemaResponse",
    "QuerySchemaTable",
    "QueryScope",
]
