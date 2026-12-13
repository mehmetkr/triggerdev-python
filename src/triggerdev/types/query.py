"""Query and dashboard resource types."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import AwareDatetime, Discriminator, Field, JsonValue

from triggerdev._models import _ApiModel

DashboardType = Literal["builtIn", "custom"]

QueryScope = Literal["environment", "project", "organization"]

QueryFormat = Literal["json", "csv"]


# ---------------------------------------------------------------------------
# Display variant models (DashboardWidgetDisplay oneOf)
# ---------------------------------------------------------------------------


class TableDisplay(_ApiModel):
    """Table display variant."""

    type: Literal["table"]
    pretty_formatting: bool | None = Field(default=None, alias="prettyFormatting")
    sorting: list[dict[str, JsonValue]] | None = None


class ChartDisplay(_ApiModel):
    """Chart display variant."""

    type: Literal["chart"]
    chart_type: Literal["bar", "line"] = Field(alias="chartType")
    x_axis_column: str | None = Field(alias="xAxisColumn")
    y_axis_columns: list[str] = Field(alias="yAxisColumns")
    group_by_column: str | None = Field(alias="groupByColumn")
    stacked: bool
    sort_by_column: str | None = Field(alias="sortByColumn")
    sort_direction: Literal["asc", "desc"] = Field(alias="sortDirection")
    aggregation: Literal["sum", "avg", "count", "min", "max"]
    series_colors: dict[str, str] | None = Field(default=None, alias="seriesColors")


class BigNumberDisplay(_ApiModel):
    """Big number display variant."""

    type: Literal["bignumber"]
    column: str
    aggregation: Literal["sum", "avg", "count", "min", "max", "first", "last"]
    sort_direction: Literal["asc", "desc"] | None = Field(default=None, alias="sortDirection")
    abbreviate: bool | None = None
    prefix: str | None = None
    suffix: str | None = None


class SectionTitleDisplay(_ApiModel):
    """Section title display variant."""

    type: Literal["title"]


DashboardWidgetDisplay = Annotated[
    TableDisplay | ChartDisplay | BigNumberDisplay | SectionTitleDisplay,
    Discriminator("type"),
]


# ---------------------------------------------------------------------------
# Position and widget models
# ---------------------------------------------------------------------------


class DashboardWidgetPosition(_ApiModel):
    """A position on the dashboard's 12-column grid."""

    x: int
    y: int
    w: int
    h: int


class DashboardWidgetInput(_ApiModel):
    """Widget input for create, replace, and add operations."""

    id: str | None = None
    title: str
    query: str | None = None
    display: DashboardWidgetDisplay
    fill_gaps: bool | None = Field(default=None, alias="fillGaps")
    position: DashboardWidgetPosition | None = None


class DashboardWidget(_ApiModel):
    """Widget as returned in a DashboardObject response."""

    id: str | None = None
    title: str | None = None
    query: str | None = None
    display: DashboardWidgetDisplay | None = None
    fill_gaps: bool | None = Field(default=None, alias="fillGaps")
    position: DashboardWidgetPosition | None = None


# ---------------------------------------------------------------------------
# Dashboard models
# ---------------------------------------------------------------------------


class DashboardObject(_ApiModel):
    """Full dashboard object returned by most dashboard endpoints."""

    id: str | None = None
    title: str | None = None
    description: str | None = None
    revision: str | None = None
    created_at: AwareDatetime | None = Field(default=None, alias="createdAt")
    updated_at: AwareDatetime | None = Field(default=None, alias="updatedAt")
    widgets: list[DashboardWidget] | None = None


class DeleteDashboardResponse(_ApiModel):
    """Response from deleting a dashboard."""

    id: str | None = None


class DashboardListWidget(_ApiModel):
    """Simplified widget in list dashboards response."""

    id: str | None = None
    title: str | None = None
    query: str | None = None
    type: Literal["bignumber", "chart", "table"] | None = None


class DashboardListItem(_ApiModel):
    """Dashboard entry in list dashboards response."""

    key: str | None = None
    title: str | None = None
    type: DashboardType | None = None
    description: str | None = None
    widgets: list[DashboardListWidget] | None = None


class ListDashboardsResult(_ApiModel):
    """Response from listing dashboards."""

    dashboards: list[DashboardListItem] | None = None


# ---------------------------------------------------------------------------
# Dashboard request bodies
# ---------------------------------------------------------------------------


class CreateDashboardRequestBody(_ApiModel):
    """Body for POST /api/v1/query/dashboards."""

    title: str
    description: str | None = None
    widgets: list[DashboardWidgetInput] | None = None


class UpdateDashboardRequestBody(_ApiModel):
    """Body for PATCH /api/v1/query/dashboards/{dashboardId}."""

    title: str | None = None
    description: str | None = None
    revision: str | None = None


class ReplaceDashboardRequestBody(_ApiModel):
    """Body for PUT /api/v1/query/dashboards/{dashboardId}."""

    title: str | None = None
    description: str | None = None
    widgets: list[DashboardWidgetInput]
    revision: str | None = None


class AddDashboardWidgetRequestBody(DashboardWidgetInput):
    """Body for POST .../widgets (extends DashboardWidgetInput with revision)."""

    revision: str | None = None


class UpdateDashboardWidgetRequestBody(_ApiModel):
    """Body for PATCH .../widgets/{widgetId}."""

    title: str | None = None
    query: str | None = None
    display: DashboardWidgetDisplay | None = None
    fill_gaps: bool | None = Field(default=None, alias="fillGaps")
    position: DashboardWidgetPosition | None = None
    revision: str | None = None


# ---------------------------------------------------------------------------
# Widget response
# ---------------------------------------------------------------------------


class AddDashboardWidgetResponse(_ApiModel):
    """Response from adding a widget to a dashboard."""

    widget_id: str | None = Field(default=None, alias="widgetId")
    dashboard: DashboardObject | None = None


# ---------------------------------------------------------------------------
# Execute query types
# ---------------------------------------------------------------------------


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


# ---------------------------------------------------------------------------
# Query schema types
# ---------------------------------------------------------------------------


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
    "AddDashboardWidgetRequestBody",
    "AddDashboardWidgetResponse",
    "BigNumberDisplay",
    "ChartDisplay",
    "CreateDashboardRequestBody",
    "DashboardListItem",
    "DashboardListWidget",
    "DashboardObject",
    "DashboardType",
    "DashboardWidget",
    "DashboardWidgetDisplay",
    "DashboardWidgetInput",
    "DashboardWidgetPosition",
    "DeleteDashboardResponse",
    "ExecuteQueryCsvResponse",
    "ExecuteQueryJsonResponse",
    "ExecuteQueryRequestBody",
    "ExecuteQueryResponse",
    "ListDashboardsResult",
    "QueryFormat",
    "QuerySchemaColumn",
    "QuerySchemaResponse",
    "QuerySchemaTable",
    "QueryScope",
    "ReplaceDashboardRequestBody",
    "SectionTitleDisplay",
    "TableDisplay",
    "UpdateDashboardRequestBody",
    "UpdateDashboardWidgetRequestBody",
]
