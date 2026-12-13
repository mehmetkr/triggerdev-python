"""Tests for dashboard resource types.

Covers: DashboardType, display variants (TableDisplay, ChartDisplay,
BigNumberDisplay, SectionTitleDisplay), DashboardWidgetDisplay
discriminated union, DashboardWidgetPosition, DashboardWidgetInput,
DashboardWidget, DashboardObject, DeleteDashboardResponse,
DashboardListWidget, DashboardListItem, ListDashboardsResult,
CreateDashboardRequestBody, UpdateDashboardRequestBody,
ReplaceDashboardRequestBody, AddDashboardWidgetRequestBody,
AddDashboardWidgetResponse, UpdateDashboardWidgetRequestBody.
"""

from __future__ import annotations

import pytest
from pydantic import TypeAdapter, ValidationError

from triggerdev.types.dashboards import (
    AddDashboardWidgetRequestBody,
    AddDashboardWidgetResponse,
    BigNumberDisplay,
    ChartDisplay,
    CreateDashboardRequestBody,
    DashboardListItem,
    DashboardListWidget,
    DashboardObject,
    DashboardWidget,
    DashboardWidgetDisplay,
    DashboardWidgetInput,
    DashboardWidgetPosition,
    DeleteDashboardResponse,
    ListDashboardsResult,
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
        data = {"type": "table", "prettyFormatting": True, "sorting": [{"col": "id", "dir": "asc"}]}
        obj = TableDisplay.model_validate(data)
        assert obj.type == "table"
        assert obj.pretty_formatting is True
        assert obj.sorting is not None

    def test_minimal(self) -> None:
        obj = TableDisplay.model_validate({"type": "table"})
        assert obj.pretty_formatting is None
        assert obj.sorting is None

    def test_type_literal(self) -> None:
        with pytest.raises(ValidationError):
            TableDisplay.model_validate({"type": "chart"})


class TestChartDisplay:
    def test_full_roundtrip(self) -> None:
        data = {
            "type": "chart",
            "chartType": "bar",
            "xAxisColumn": "date",
            "yAxisColumns": ["count"],
            "groupByColumn": "status",
            "stacked": False,
            "sortByColumn": "date",
            "sortDirection": "asc",
            "aggregation": "sum",
            "seriesColors": {"COMPLETED": "#00ff00"},
        }
        obj = ChartDisplay.model_validate(data)
        assert obj.type == "chart"
        assert obj.chart_type == "bar"
        assert obj.x_axis_column == "date"
        assert obj.y_axis_columns == ["count"]
        assert obj.stacked is False
        assert obj.series_colors == {"COMPLETED": "#00ff00"}

    def test_nullable_required_fields(self) -> None:
        data = {
            "type": "chart",
            "chartType": "line",
            "xAxisColumn": None,
            "yAxisColumns": ["v"],
            "groupByColumn": None,
            "stacked": True,
            "sortByColumn": None,
            "sortDirection": "desc",
            "aggregation": "avg",
        }
        obj = ChartDisplay.model_validate(data)
        assert obj.x_axis_column is None
        assert obj.group_by_column is None
        assert obj.sort_by_column is None

    def test_missing_required(self) -> None:
        with pytest.raises(ValidationError):
            ChartDisplay.model_validate({"type": "chart"})

    def test_alias_roundtrip(self) -> None:
        data = {
            "type": "chart",
            "chartType": "bar",
            "xAxisColumn": "x",
            "yAxisColumns": ["y"],
            "groupByColumn": "g",
            "stacked": True,
            "sortByColumn": "s",
            "sortDirection": "asc",
            "aggregation": "count",
        }
        obj = ChartDisplay.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "chartType" in dumped
        assert "xAxisColumn" in dumped
        assert "yAxisColumns" in dumped
        assert "groupByColumn" in dumped
        assert "sortByColumn" in dumped
        assert "sortDirection" in dumped
        restored = ChartDisplay.model_validate(dumped)
        assert restored == obj


class TestBigNumberDisplay:
    def test_full_roundtrip(self) -> None:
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
        assert obj.prefix == "$"

    def test_minimal(self) -> None:
        obj = BigNumberDisplay.model_validate({"type": "bignumber", "column": "c", "aggregation": "count"})
        assert obj.sort_direction is None
        assert obj.abbreviate is None
        assert obj.prefix is None
        assert obj.suffix is None

    def test_missing_required(self) -> None:
        with pytest.raises(ValidationError):
            BigNumberDisplay.model_validate({"type": "bignumber"})


class TestSectionTitleDisplay:
    def test_roundtrip(self) -> None:
        obj = SectionTitleDisplay.model_validate({"type": "title"})
        assert obj.type == "title"

    def test_type_literal(self) -> None:
        with pytest.raises(ValidationError):
            SectionTitleDisplay.model_validate({"type": "table"})


# ---------------------------------------------------------------------------
# DashboardWidgetDisplay (discriminated union)
# ---------------------------------------------------------------------------


class TestDashboardWidgetDisplay:
    def test_table_discriminated(self) -> None:
        ta = TypeAdapter(DashboardWidgetDisplay)
        obj = ta.validate_python({"type": "table"})
        assert isinstance(obj, TableDisplay)

    def test_chart_discriminated(self) -> None:
        ta = TypeAdapter(DashboardWidgetDisplay)
        data = {
            "type": "chart",
            "chartType": "bar",
            "xAxisColumn": None,
            "yAxisColumns": ["v"],
            "groupByColumn": None,
            "stacked": False,
            "sortByColumn": None,
            "sortDirection": "asc",
            "aggregation": "sum",
        }
        obj = ta.validate_python(data)
        assert isinstance(obj, ChartDisplay)

    def test_bignumber_discriminated(self) -> None:
        ta = TypeAdapter(DashboardWidgetDisplay)
        obj = ta.validate_python({"type": "bignumber", "column": "c", "aggregation": "count"})
        assert isinstance(obj, BigNumberDisplay)

    def test_title_discriminated(self) -> None:
        ta = TypeAdapter(DashboardWidgetDisplay)
        obj = ta.validate_python({"type": "title"})
        assert isinstance(obj, SectionTitleDisplay)

    def test_invalid_discriminator(self) -> None:
        ta = TypeAdapter(DashboardWidgetDisplay)
        with pytest.raises(ValidationError):
            ta.validate_python({"type": "unknown"})


# ---------------------------------------------------------------------------
# DashboardWidgetPosition
# ---------------------------------------------------------------------------


class TestDashboardWidgetPosition:
    def test_roundtrip(self) -> None:
        data = {"x": 0, "y": 0, "w": 6, "h": 4}
        obj = DashboardWidgetPosition.model_validate(data)
        assert obj.x == 0
        assert obj.w == 6

    def test_all_required(self) -> None:
        with pytest.raises(ValidationError):
            DashboardWidgetPosition.model_validate({"x": 0})


# ---------------------------------------------------------------------------
# DashboardWidgetInput
# ---------------------------------------------------------------------------


class TestDashboardWidgetInput:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "w1",
            "title": "My Widget",
            "query": "SELECT 1",
            "display": {"type": "title"},
            "fillGaps": True,
            "position": {"x": 0, "y": 0, "w": 6, "h": 4},
        }
        obj = DashboardWidgetInput.model_validate(data)
        assert obj.id == "w1"
        assert obj.title == "My Widget"
        assert obj.fill_gaps is True
        assert isinstance(obj.display, SectionTitleDisplay)

    def test_title_and_display_required(self) -> None:
        with pytest.raises(ValidationError):
            DashboardWidgetInput.model_validate({})

    def test_minimal(self) -> None:
        obj = DashboardWidgetInput.model_validate({"title": "T", "display": {"type": "title"}})
        assert obj.id is None
        assert obj.query is None
        assert obj.fill_gaps is None
        assert obj.position is None

    def test_display_discriminated_in_field(self) -> None:
        data = {
            "title": "T",
            "display": {"type": "bignumber", "column": "c", "aggregation": "count"},
        }
        obj = DashboardWidgetInput.model_validate(data)
        assert isinstance(obj.display, BigNumberDisplay)

    def test_invalid_display_type(self) -> None:
        with pytest.raises(ValidationError):
            DashboardWidgetInput.model_validate({"title": "T", "display": {"type": "unknown"}})


# ---------------------------------------------------------------------------
# DashboardWidget
# ---------------------------------------------------------------------------


class TestDashboardWidget:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "w1",
            "title": "W",
            "query": "SELECT 1",
            "display": {"type": "title"},
            "fillGaps": False,
            "position": {"x": 0, "y": 0, "w": 12, "h": 3},
        }
        obj = DashboardWidget.model_validate(data)
        assert obj.id == "w1"
        assert obj.title == "W"

    def test_all_optional(self) -> None:
        obj = DashboardWidget.model_validate({})
        assert obj.id is None
        assert obj.title is None
        assert obj.display is None


# ---------------------------------------------------------------------------
# DashboardObject
# ---------------------------------------------------------------------------


class TestDashboardObject:
    def test_full_roundtrip(self) -> None:
        data = {
            "id": "d1",
            "title": "Dashboard",
            "description": "desc",
            "revision": "rev_1",
            "createdAt": "2024-01-01T00:00:00Z",
            "updatedAt": "2024-06-01T00:00:00Z",
            "widgets": [{"id": "w1", "title": "W"}],
        }
        obj = DashboardObject.model_validate(data)
        assert obj.id == "d1"
        assert obj.created_at is not None
        assert obj.widgets is not None
        assert len(obj.widgets) == 1

    def test_all_optional(self) -> None:
        obj = DashboardObject.model_validate({})
        assert obj.id is None
        assert obj.widgets is None

    def test_alias_roundtrip(self) -> None:
        data = {"createdAt": "2024-01-01T00:00:00Z", "updatedAt": "2024-06-01T00:00:00Z"}
        obj = DashboardObject.model_validate(data)
        dumped = obj.model_dump(by_alias=True)
        assert "createdAt" in dumped
        assert "updatedAt" in dumped
        restored = DashboardObject.model_validate(dumped)
        assert restored == obj


# ---------------------------------------------------------------------------
# DeleteDashboardResponse
# ---------------------------------------------------------------------------


class TestDeleteDashboardResponse:
    def test_roundtrip(self) -> None:
        obj = DeleteDashboardResponse.model_validate({"id": "d1"})
        assert obj.id == "d1"

    def test_all_optional(self) -> None:
        obj = DeleteDashboardResponse.model_validate({})
        assert obj.id is None


# ---------------------------------------------------------------------------
# DashboardListWidget
# ---------------------------------------------------------------------------


class TestDashboardListWidget:
    def test_roundtrip(self) -> None:
        data = {"id": "w1", "title": "W", "query": "SELECT 1", "type": "chart"}
        obj = DashboardListWidget.model_validate(data)
        assert obj.type == "chart"

    def test_all_optional(self) -> None:
        obj = DashboardListWidget.model_validate({})
        assert obj.id is None
        assert obj.type is None


# ---------------------------------------------------------------------------
# DashboardListItem
# ---------------------------------------------------------------------------


class TestDashboardListItem:
    def test_full_roundtrip(self) -> None:
        data = {
            "key": "k1",
            "title": "Dashboard",
            "type": "custom",
            "description": "desc",
            "widgets": [{"id": "w1"}],
        }
        obj = DashboardListItem.model_validate(data)
        assert obj.key == "k1"
        assert obj.type == "custom"
        assert obj.widgets is not None

    def test_all_optional(self) -> None:
        obj = DashboardListItem.model_validate({})
        assert obj.key is None


# ---------------------------------------------------------------------------
# ListDashboardsResult
# ---------------------------------------------------------------------------


class TestListDashboardsResult:
    def test_roundtrip(self) -> None:
        data = {"dashboards": [{"key": "k1", "title": "D"}]}
        obj = ListDashboardsResult.model_validate(data)
        assert obj.dashboards is not None
        assert len(obj.dashboards) == 1

    def test_all_optional(self) -> None:
        obj = ListDashboardsResult.model_validate({})
        assert obj.dashboards is None


# ---------------------------------------------------------------------------
# Dashboard request bodies
# ---------------------------------------------------------------------------


class TestCreateDashboardRequestBody:
    def test_full_roundtrip(self) -> None:
        data = {
            "title": "New Dashboard",
            "description": "desc",
            "widgets": [{"title": "W", "display": {"type": "title"}}],
        }
        obj = CreateDashboardRequestBody.model_validate(data)
        assert obj.title == "New Dashboard"
        assert obj.widgets is not None

    def test_title_required(self) -> None:
        with pytest.raises(ValidationError):
            CreateDashboardRequestBody.model_validate({})

    def test_minimal(self) -> None:
        obj = CreateDashboardRequestBody.model_validate({"title": "T"})
        assert obj.description is None
        assert obj.widgets is None


class TestUpdateDashboardRequestBody:
    def test_full_roundtrip(self) -> None:
        data = {"title": "Updated", "description": "new desc", "revision": "rev_2"}
        obj = UpdateDashboardRequestBody.model_validate(data)
        assert obj.title == "Updated"
        assert obj.revision == "rev_2"

    def test_all_optional(self) -> None:
        obj = UpdateDashboardRequestBody.model_validate({})
        assert obj.title is None
        assert obj.description is None
        assert obj.revision is None


class TestReplaceDashboardRequestBody:
    def test_full_roundtrip(self) -> None:
        data = {
            "title": "Replaced",
            "description": "desc",
            "widgets": [{"title": "W", "display": {"type": "title"}}],
            "revision": "rev_2",
        }
        obj = ReplaceDashboardRequestBody.model_validate(data)
        assert obj.title == "Replaced"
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
            "revision": "rev_1",
        }
        obj = AddDashboardWidgetRequestBody.model_validate(data)
        assert obj.title == "W"
        assert obj.revision == "rev_1"
        assert isinstance(obj, DashboardWidgetInput)

    def test_revision_optional(self) -> None:
        obj = AddDashboardWidgetRequestBody.model_validate({"title": "W", "display": {"type": "title"}})
        assert obj.revision is None


class TestAddDashboardWidgetResponse:
    def test_roundtrip(self) -> None:
        data = {
            "widgetId": "w1",
            "dashboard": {"id": "d1", "title": "D"},
        }
        obj = AddDashboardWidgetResponse.model_validate(data)
        assert obj.widget_id == "w1"
        assert obj.dashboard is not None
        assert obj.dashboard.id == "d1"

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
            "display": {"type": "title"},
            "fillGaps": True,
            "position": {"x": 0, "y": 0, "w": 6, "h": 4},
            "revision": "rev_2",
        }
        obj = UpdateDashboardWidgetRequestBody.model_validate(data)
        assert obj.title == "Updated"
        assert obj.revision == "rev_2"
        assert obj.fill_gaps is True

    def test_all_optional(self) -> None:
        obj = UpdateDashboardWidgetRequestBody.model_validate({})
        assert obj.title is None
        assert obj.revision is None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


class TestDashboardPublicAPI:
    def test_all_exports_sorted(self) -> None:
        from triggerdev.types.dashboards import __all__

        assert __all__ == sorted(__all__)

    def test_all_exports_count(self) -> None:
        from triggerdev.types.dashboards import __all__

        assert len(__all__) == 20
