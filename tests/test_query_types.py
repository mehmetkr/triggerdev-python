"""Tests for query/dashboards Pydantic models.

Verifies JSON roundtrip, alias resolution, discriminated unions,
nullable required fields, nested structures, and public API exports.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from triggerdev.types.query import (
    AddDashboardWidgetRequestBody,
    AddDashboardWidgetResponse,
    BigNumberDisplay,
    ChartDisplay,
    CreateDashboardRequestBody,
    DashboardListItem,
    DashboardListWidget,
    DashboardObject,
    DashboardWidget,
    DashboardWidgetInput,
    DashboardWidgetPosition,
    DeleteDashboardResponse,
    ExecuteQueryCsvResponse,
    ExecuteQueryJsonResponse,
    ExecuteQueryRequestBody,
    ListDashboardsResult,
    QuerySchemaColumn,
    QuerySchemaResponse,
    QuerySchemaTable,
    ReplaceDashboardRequestBody,
    SectionTitleDisplay,
    TableDisplay,
    UpdateDashboardRequestBody,
    UpdateDashboardWidgetRequestBody,
)

# ---------------------------------------------------------------------------
# Display variant models
# ---------------------------------------------------------------------------


class TestTableDisplay:
    def test_roundtrip(self) -> None:
        data = {"type": "table", "prettyFormatting": True, "sorting": [{"id": "col1", "desc": True}]}
        obj = TableDisplay.model_validate(data)
        assert obj.type == "table"
        assert obj.pretty_formatting is True
        assert obj.sorting is not None
        assert obj.sorting[0]["id"] == "col1"
        dumped = obj.model_dump(by_alias=True)
        assert dumped["prettyFormatting"] is True

    def test_minimal(self) -> None:
        obj = TableDisplay.model_validate({"type": "table"})
        assert obj.type == "table"
        assert obj.pretty_formatting is None
        assert obj.sorting is None

    def test_type_required(self) -> None:
        with pytest.raises(ValidationError):
            TableDisplay.model_validate({})


class TestChartDisplay:
    def test_full_roundtrip(self) -> None:
        data = {
            "type": "chart",
            "chartType": "bar",
            "xAxisColumn": "date",
            "yAxisColumns": ["count", "total"],
            "groupByColumn": "status",
            "stacked": True,
            "sortByColumn": None,
            "sortDirection": "asc",
            "aggregation": "sum",
            "seriesColors": {"success": "#00ff00"},
        }
        obj = ChartDisplay.model_validate(data)
        assert obj.chart_type == "bar"
        assert obj.x_axis_column == "date"
        assert obj.y_axis_columns == ["count", "total"]
        assert obj.group_by_column == "status"
        assert obj.stacked is True
        assert obj.sort_by_column is None
        assert obj.sort_direction == "asc"
        assert obj.aggregation == "sum"
        assert obj.series_colors == {"success": "#00ff00"}

    def test_nullable_required_fields(self) -> None:
        data = {
            "type": "chart",
            "chartType": "line",
            "xAxisColumn": None,
            "yAxisColumns": [],
            "groupByColumn": None,
            "stacked": False,
            "sortByColumn": None,
            "sortDirection": "desc",
            "aggregation": "avg",
        }
        obj = ChartDisplay.model_validate(data)
        assert obj.x_axis_column is None
        assert obj.group_by_column is None
        assert obj.sort_by_column is None

    def test_missing_required_fields(self) -> None:
        with pytest.raises(ValidationError):
            ChartDisplay.model_validate({"type": "chart"})

    def test_series_colors_optional(self) -> None:
        data = {
            "type": "chart",
            "chartType": "bar",
            "xAxisColumn": None,
            "yAxisColumns": ["v"],
            "groupByColumn": None,
            "stacked": False,
            "sortByColumn": None,
            "sortDirection": "asc",
            "aggregation": "count",
        }
        obj = ChartDisplay.model_validate(data)
        assert obj.series_colors is None

    def test_alias_roundtrip(self) -> None:
        data = {
            "type": "chart",
            "chartType": "line",
            "xAxisColumn": "x",
            "yAxisColumns": ["y"],
            "groupByColumn": "g",
            "stacked": True,
            "sortByColumn": "s",
            "sortDirection": "desc",
            "aggregation": "max",
        }
        obj = ChartDisplay.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "chartType" in dumped
        assert "xAxisColumn" in dumped
        assert "yAxisColumns" in dumped
        assert "groupByColumn" in dumped
        assert "sortByColumn" in dumped
        assert "sortDirection" in dumped


class TestBigNumberDisplay:
    def test_roundtrip(self) -> None:
        data = {
            "type": "bignumber",
            "column": "total",
            "aggregation": "sum",
            "sortDirection": "desc",
            "abbreviate": True,
            "prefix": "$",
            "suffix": "USD",
        }
        obj = BigNumberDisplay.model_validate(data)
        assert obj.type == "bignumber"
        assert obj.column == "total"
        assert obj.aggregation == "sum"
        assert obj.sort_direction == "desc"
        assert obj.abbreviate is True
        assert obj.prefix == "$"
        assert obj.suffix == "USD"

    def test_minimal(self) -> None:
        obj = BigNumberDisplay.model_validate({"type": "bignumber", "column": "c", "aggregation": "count"})
        assert obj.sort_direction is None
        assert obj.abbreviate is None
        assert obj.prefix is None
        assert obj.suffix is None

    def test_aggregation_values(self) -> None:
        for agg in ("sum", "avg", "count", "min", "max", "first", "last"):
            obj = BigNumberDisplay.model_validate({"type": "bignumber", "column": "c", "aggregation": agg})
            assert obj.aggregation == agg


class TestSectionTitleDisplay:
    def test_roundtrip(self) -> None:
        obj = SectionTitleDisplay.model_validate({"type": "title"})
        assert obj.type == "title"
        dumped = obj.model_dump(by_alias=True)
        assert dumped == {"type": "title"}

    def test_type_required(self) -> None:
        with pytest.raises(ValidationError):
            SectionTitleDisplay.model_validate({})


# ---------------------------------------------------------------------------
# Discriminated union: DashboardWidgetDisplay
# ---------------------------------------------------------------------------


class TestDashboardWidgetDisplay:
    def test_table_variant(self) -> None:
        obj = DashboardWidgetInput.model_validate(
            {
                "title": "T",
                "display": {"type": "table"},
            }
        )
        assert isinstance(obj.display, TableDisplay)

    def test_chart_variant(self) -> None:
        obj = DashboardWidgetInput.model_validate(
            {
                "title": "T",
                "display": {
                    "type": "chart",
                    "chartType": "bar",
                    "xAxisColumn": None,
                    "yAxisColumns": [],
                    "groupByColumn": None,
                    "stacked": False,
                    "sortByColumn": None,
                    "sortDirection": "asc",
                    "aggregation": "sum",
                },
            }
        )
        assert isinstance(obj.display, ChartDisplay)

    def test_bignumber_variant(self) -> None:
        obj = DashboardWidgetInput.model_validate(
            {
                "title": "T",
                "display": {"type": "bignumber", "column": "c", "aggregation": "count"},
            }
        )
        assert isinstance(obj.display, BigNumberDisplay)

    def test_title_variant(self) -> None:
        obj = DashboardWidgetInput.model_validate(
            {
                "title": "T",
                "display": {"type": "title"},
            }
        )
        assert isinstance(obj.display, SectionTitleDisplay)

    def test_invalid_type(self) -> None:
        with pytest.raises(ValidationError):
            DashboardWidgetInput.model_validate(
                {
                    "title": "T",
                    "display": {"type": "unknown"},
                }
            )


# ---------------------------------------------------------------------------
# DashboardWidgetPosition
# ---------------------------------------------------------------------------


class TestDashboardWidgetPosition:
    def test_roundtrip(self) -> None:
        data = {"x": 0, "y": 0, "w": 6, "h": 10}
        obj = DashboardWidgetPosition.model_validate(data)
        assert obj.x == 0
        assert obj.y == 0
        assert obj.w == 6
        assert obj.h == 10

    def test_all_required(self) -> None:
        with pytest.raises(ValidationError):
            DashboardWidgetPosition.model_validate({"x": 0, "y": 0})


# ---------------------------------------------------------------------------
# DashboardWidgetInput
# ---------------------------------------------------------------------------


class TestDashboardWidgetInput:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "widget_1",
            "title": "My Widget",
            "query": "SELECT count() FROM runs",
            "display": {"type": "table"},
            "fillGaps": True,
            "position": {"x": 0, "y": 0, "w": 12, "h": 8},
        }
        obj = DashboardWidgetInput.model_validate(data)
        assert obj.id == "widget_1"
        assert obj.title == "My Widget"
        assert obj.query == "SELECT count() FROM runs"
        assert obj.fill_gaps is True
        assert obj.position is not None
        assert obj.position.w == 12

    def test_title_and_display_required(self) -> None:
        with pytest.raises(ValidationError):
            DashboardWidgetInput.model_validate({})

    def test_minimal(self) -> None:
        obj = DashboardWidgetInput.model_validate({"title": "T", "display": {"type": "title"}})
        assert obj.id is None
        assert obj.query is None
        assert obj.fill_gaps is None
        assert obj.position is None

    def test_alias_serialization(self) -> None:
        obj = DashboardWidgetInput(title="T", display=SectionTitleDisplay(type="title"), fill_gaps=True)
        dumped = obj.model_dump(by_alias=True)
        assert "fillGaps" in dumped


# ---------------------------------------------------------------------------
# DashboardWidget (response-side, all optional)
# ---------------------------------------------------------------------------


class TestDashboardWidget:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "w1",
            "title": "Widget",
            "query": "SELECT 1",
            "display": {"type": "table"},
            "fillGaps": False,
            "position": {"x": 0, "y": 0, "w": 6, "h": 4},
        }
        obj = DashboardWidget.model_validate(data)
        assert obj.id == "w1"
        assert isinstance(obj.display, TableDisplay)
        assert obj.fill_gaps is False
        assert obj.position is not None

    def test_all_optional(self) -> None:
        obj = DashboardWidget.model_validate({})
        assert obj.id is None
        assert obj.title is None
        assert obj.query is None
        assert obj.display is None
        assert obj.fill_gaps is None
        assert obj.position is None


# ---------------------------------------------------------------------------
# DashboardObject
# ---------------------------------------------------------------------------


class TestDashboardObject:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "dashboard_123",
            "title": "My Dashboard",
            "description": "Overview",
            "revision": "rev_abc",
            "createdAt": "2026-01-01T00:00:00Z",
            "updatedAt": "2026-01-02T00:00:00Z",
            "widgets": [{"id": "w1", "title": "W", "display": {"type": "table"}}],
        }
        obj = DashboardObject.model_validate(data)
        assert obj.id == "dashboard_123"
        assert obj.revision == "rev_abc"
        assert obj.created_at is not None
        assert obj.updated_at is not None
        assert obj.widgets is not None
        assert len(obj.widgets) == 1
        assert isinstance(obj.widgets[0], DashboardWidget)

    def test_all_optional(self) -> None:
        obj = DashboardObject.model_validate({})
        assert obj.id is None
        assert obj.widgets is None

    def test_alias_roundtrip(self) -> None:
        data = {"createdAt": "2026-01-01T00:00:00Z", "updatedAt": "2026-01-01T00:00:00Z"}
        obj = DashboardObject.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "createdAt" in dumped
        assert "updatedAt" in dumped


# ---------------------------------------------------------------------------
# DeleteDashboardResponse
# ---------------------------------------------------------------------------


class TestDeleteDashboardResponse:
    def test_roundtrip(self) -> None:
        obj = DeleteDashboardResponse.model_validate({"id": "dashboard_456"})
        assert obj.id == "dashboard_456"

    def test_optional(self) -> None:
        obj = DeleteDashboardResponse.model_validate({})
        assert obj.id is None


# ---------------------------------------------------------------------------
# Dashboard list types
# ---------------------------------------------------------------------------


class TestDashboardListWidget:
    def test_roundtrip(self) -> None:
        data = {"id": "w1", "title": "Total", "query": "SELECT count() FROM runs", "type": "bignumber"}
        obj = DashboardListWidget.model_validate(data)
        assert obj.id == "w1"
        assert obj.type == "bignumber"

    def test_all_optional(self) -> None:
        obj = DashboardListWidget.model_validate({})
        assert obj.id is None
        assert obj.type is None


class TestDashboardListItem:
    def test_roundtrip(self) -> None:
        data = {
            "key": "overview",
            "title": "Overview",
            "type": "builtIn",
            "description": "Main dashboard",
            "widgets": [{"id": "w1", "title": "Total", "query": "SELECT 1", "type": "bignumber"}],
        }
        obj = DashboardListItem.model_validate(data)
        assert obj.key == "overview"
        assert obj.type == "builtIn"
        assert obj.widgets is not None
        assert len(obj.widgets) == 1
        assert isinstance(obj.widgets[0], DashboardListWidget)

    def test_custom_type(self) -> None:
        obj = DashboardListItem.model_validate({"type": "custom"})
        assert obj.type == "custom"

    def test_all_optional(self) -> None:
        obj = DashboardListItem.model_validate({})
        assert obj.key is None


class TestListDashboardsResult:
    def test_roundtrip(self) -> None:
        data = {"dashboards": [{"key": "k1", "title": "D1"}]}
        obj = ListDashboardsResult.model_validate(data)
        assert obj.dashboards is not None
        assert len(obj.dashboards) == 1
        assert obj.dashboards[0].key == "k1"

    def test_empty(self) -> None:
        obj = ListDashboardsResult.model_validate({"dashboards": []})
        assert obj.dashboards == []


# ---------------------------------------------------------------------------
# Dashboard request body types
# ---------------------------------------------------------------------------


class TestCreateDashboardRequestBody:
    def test_full_roundtrip(self) -> None:
        data = {
            "title": "My Dashboard",
            "description": "A dashboard",
            "widgets": [{"title": "W", "display": {"type": "title"}}],
        }
        obj = CreateDashboardRequestBody.model_validate(data)
        assert obj.title == "My Dashboard"
        assert obj.description == "A dashboard"
        assert obj.widgets is not None
        assert len(obj.widgets) == 1

    def test_title_required(self) -> None:
        with pytest.raises(ValidationError):
            CreateDashboardRequestBody.model_validate({})

    def test_minimal(self) -> None:
        obj = CreateDashboardRequestBody.model_validate({"title": "T"})
        assert obj.description is None
        assert obj.widgets is None


class TestUpdateDashboardRequestBody:
    def test_roundtrip(self) -> None:
        data = {"title": "New Title", "description": "New desc", "revision": "rev_1"}
        obj = UpdateDashboardRequestBody.model_validate(data)
        assert obj.title == "New Title"
        assert obj.revision == "rev_1"

    def test_all_optional(self) -> None:
        obj = UpdateDashboardRequestBody.model_validate({})
        assert obj.title is None
        assert obj.description is None
        assert obj.revision is None


class TestReplaceDashboardRequestBody:
    def test_full_roundtrip(self) -> None:
        data = {
            "title": "Updated",
            "description": "New",
            "widgets": [{"title": "W", "display": {"type": "table"}}],
            "revision": "rev_2",
        }
        obj = ReplaceDashboardRequestBody.model_validate(data)
        assert obj.title == "Updated"
        assert obj.widgets is not None
        assert len(obj.widgets) == 1
        assert obj.revision == "rev_2"

    def test_widgets_required(self) -> None:
        with pytest.raises(ValidationError):
            ReplaceDashboardRequestBody.model_validate({})

    def test_minimal(self) -> None:
        obj = ReplaceDashboardRequestBody.model_validate({"widgets": []})
        assert obj.title is None
        assert obj.description is None
        assert obj.revision is None


# ---------------------------------------------------------------------------
# Widget request/response types
# ---------------------------------------------------------------------------


class TestAddDashboardWidgetRequestBody:
    def test_inherits_widget_input(self) -> None:
        data = {
            "title": "W",
            "display": {"type": "title"},
            "revision": "rev_3",
        }
        obj = AddDashboardWidgetRequestBody.model_validate(data)
        assert obj.title == "W"
        assert isinstance(obj.display, SectionTitleDisplay)
        assert obj.revision == "rev_3"

    def test_revision_optional(self) -> None:
        obj = AddDashboardWidgetRequestBody.model_validate({"title": "W", "display": {"type": "title"}})
        assert obj.revision is None

    def test_title_and_display_required(self) -> None:
        with pytest.raises(ValidationError):
            AddDashboardWidgetRequestBody.model_validate({"revision": "rev"})


class TestAddDashboardWidgetResponse:
    def test_roundtrip(self) -> None:
        data = {
            "widgetId": "widget_new",
            "dashboard": {"id": "dashboard_1", "title": "D"},
        }
        obj = AddDashboardWidgetResponse.model_validate(data)
        assert obj.widget_id == "widget_new"
        assert obj.dashboard is not None
        assert obj.dashboard.id == "dashboard_1"

    def test_all_optional(self) -> None:
        obj = AddDashboardWidgetResponse.model_validate({})
        assert obj.widget_id is None
        assert obj.dashboard is None

    def test_alias_roundtrip(self) -> None:
        data = {"widgetId": "w1"}
        obj = AddDashboardWidgetResponse.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "widgetId" in dumped


class TestUpdateDashboardWidgetRequestBody:
    def test_full_roundtrip(self) -> None:
        data = {
            "title": "Updated",
            "query": "SELECT 1",
            "display": {"type": "table"},
            "fillGaps": True,
            "position": {"x": 0, "y": 0, "w": 6, "h": 4},
            "revision": "rev_4",
        }
        obj = UpdateDashboardWidgetRequestBody.model_validate(data)
        assert obj.title == "Updated"
        assert isinstance(obj.display, TableDisplay)
        assert obj.fill_gaps is True
        assert obj.position is not None
        assert obj.revision == "rev_4"

    def test_all_optional(self) -> None:
        obj = UpdateDashboardWidgetRequestBody.model_validate({})
        assert obj.title is None
        assert obj.display is None
        assert obj.fill_gaps is None
        assert obj.position is None
        assert obj.revision is None


# ---------------------------------------------------------------------------
# ExecuteQuery types
# ---------------------------------------------------------------------------


class TestExecuteQueryRequestBody:
    def test_full_roundtrip(self) -> None:
        data = {
            "query": "SELECT count() FROM runs",
            "scope": "project",
            "period": "7d",
            "format": "json",
        }
        obj = ExecuteQueryRequestBody.model_validate(data)
        assert obj.query == "SELECT count() FROM runs"
        assert obj.scope == "project"
        assert obj.period == "7d"
        assert obj.format == "json"

    def test_query_required(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteQueryRequestBody.model_validate({})

    def test_minimal(self) -> None:
        obj = ExecuteQueryRequestBody.model_validate({"query": "SELECT 1"})
        assert obj.scope is None
        assert obj.period is None
        assert obj.from_ is None
        assert obj.to is None
        assert obj.format is None

    def test_from_alias(self) -> None:
        data = {"query": "Q", "from": "2026-01-01T00:00:00Z", "to": "2026-01-31T23:59:59Z"}
        obj = ExecuteQueryRequestBody.model_validate(data)
        assert obj.from_ is not None
        assert obj.to is not None
        dumped = obj.model_dump(by_alias=True)
        assert "from" in dumped

    def test_constructor_snake_case(self) -> None:
        obj = ExecuteQueryRequestBody(query="Q", from_=None)
        assert obj.from_ is None


class TestExecuteQueryJsonResponse:
    def test_roundtrip(self) -> None:
        data = {"format": "json", "results": [{"run_id": "r1", "status": "COMPLETED"}]}
        obj = ExecuteQueryJsonResponse.model_validate(data)
        assert obj.format == "json"
        assert obj.results is not None
        assert obj.results[0]["run_id"] == "r1"

    def test_format_required(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteQueryJsonResponse.model_validate({})


class TestExecuteQueryCsvResponse:
    def test_roundtrip(self) -> None:
        data = {"format": "csv", "results": "run_id,status\nr1,COMPLETED"}
        obj = ExecuteQueryCsvResponse.model_validate(data)
        assert obj.format == "csv"
        assert obj.results is not None
        assert "run_id" in obj.results

    def test_format_required(self) -> None:
        with pytest.raises(ValidationError):
            ExecuteQueryCsvResponse.model_validate({})


class TestExecuteQueryResponse:
    def test_json_discriminated(self) -> None:
        from pydantic import TypeAdapter

        from triggerdev.types.query import ExecuteQueryResponse

        ta = TypeAdapter(ExecuteQueryResponse)
        data = {"format": "json", "results": []}
        obj = ta.validate_python(data)
        assert isinstance(obj, ExecuteQueryJsonResponse)

    def test_csv_discriminated(self) -> None:
        from pydantic import TypeAdapter

        from triggerdev.types.query import ExecuteQueryResponse

        ta = TypeAdapter(ExecuteQueryResponse)
        data = {"format": "csv", "results": "a,b\n1,2"}
        obj = ta.validate_python(data)
        assert isinstance(obj, ExecuteQueryCsvResponse)


# ---------------------------------------------------------------------------
# QuerySchema types
# ---------------------------------------------------------------------------


class TestQuerySchemaColumn:
    def test_roundtrip(self) -> None:
        data = {
            "name": "status",
            "type": "String",
            "description": "Run status",
            "example": "COMPLETED",
            "allowedValues": ["COMPLETED", "FAILED"],
            "coreColumn": True,
        }
        obj = QuerySchemaColumn.model_validate(data)
        assert obj.name == "status"
        assert obj.type == "String"
        assert obj.allowed_values == ["COMPLETED", "FAILED"]
        assert obj.core_column is True

    def test_all_optional(self) -> None:
        obj = QuerySchemaColumn.model_validate({})
        assert obj.name is None
        assert obj.allowed_values is None

    def test_alias_roundtrip(self) -> None:
        obj = QuerySchemaColumn(name="n", core_column=True, allowed_values=["a"])
        dumped = obj.model_dump(by_alias=True)
        assert "allowedValues" in dumped
        assert "coreColumn" in dumped


class TestQuerySchemaTable:
    def test_roundtrip(self) -> None:
        data = {
            "name": "runs",
            "description": "Run data",
            "timeColumn": "triggered_at",
            "columns": [{"name": "status", "type": "String"}],
        }
        obj = QuerySchemaTable.model_validate(data)
        assert obj.name == "runs"
        assert obj.time_column == "triggered_at"
        assert obj.columns is not None
        assert len(obj.columns) == 1
        assert isinstance(obj.columns[0], QuerySchemaColumn)

    def test_all_optional(self) -> None:
        obj = QuerySchemaTable.model_validate({})
        assert obj.name is None
        assert obj.columns is None

    def test_alias_roundtrip(self) -> None:
        obj = QuerySchemaTable(name="t", time_column="ts")
        dumped = obj.model_dump(by_alias=True)
        assert "timeColumn" in dumped


class TestQuerySchemaResponse:
    def test_roundtrip(self) -> None:
        data = {"tables": [{"name": "runs", "columns": [{"name": "run_id"}]}]}
        obj = QuerySchemaResponse.model_validate(data)
        assert obj.tables is not None
        assert len(obj.tables) == 1
        assert obj.tables[0].columns is not None

    def test_empty(self) -> None:
        obj = QuerySchemaResponse.model_validate({})
        assert obj.tables is None


# ---------------------------------------------------------------------------
# Public API exports
# ---------------------------------------------------------------------------


class TestPublicApi:
    def test_all_exports(self) -> None:
        import triggerdev.types.query as mod

        expected = {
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
        }
        assert set(mod.__all__) == expected
        assert len(mod.__all__) == 29

    def test_all_sorted(self) -> None:
        import triggerdev.types.query as mod

        assert mod.__all__ == sorted(mod.__all__)
