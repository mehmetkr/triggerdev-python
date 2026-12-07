"""Tests for pagination iterators (sync and async)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import httpx2
import pytest
import respx

from triggerdev._pagination import (
    AsyncCursorPage,
    AsyncOffsetPage,
    SyncCursorPage,
    SyncOffsetPage,
)

if TYPE_CHECKING:
    from triggerdev import AsyncClient, Client


def _run_item(run_id: str) -> dict[str, Any]:
    return {
        "id": run_id,
        "status": "COMPLETED",
        "taskIdentifier": "my-task",
        "env": {"id": "env_1", "name": "dev"},
        "isTest": False,
        "createdAt": "2024-01-01T00:00:00Z",
        "updatedAt": "2024-01-01T00:01:00Z",
    }


def _session_item(session_id: str) -> dict[str, Any]:
    return {
        "id": session_id,
        "type": "chat.agent",
        "taskIdentifier": "my-chat",
        "tags": [],
        "status": "COMPLETED",
        "createdAt": "2024-01-01T00:00:00Z",
        "updatedAt": "2024-01-01T00:01:00Z",
    }


def _schedule_item(schedule_id: str) -> dict[str, Any]:
    return {
        "id": schedule_id,
        "task": "my-task",
        "type": "DECLARATIVE",
        "active": True,
        "generator": {"type": "CRON", "expression": "0 * * * *"},
        "environments": [],
    }


class TestSyncCursorPageIteration:
    """Single-page item iteration via __iter__."""

    @respx.mock
    def test_iter_yields_data_items(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_1"), _run_item("run_2")],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.runs.list()
        assert isinstance(page, SyncCursorPage)
        items = list(page)
        assert len(items) == 2
        assert items[0].id == "run_1"
        assert items[1].id == "run_2"

    @respx.mock
    def test_len_returns_item_count(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_1"), _run_item("run_2"), _run_item("run_3")],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.runs.list()
        assert len(page) == 3

    @respx.mock
    def test_empty_data_yields_nothing(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [], "pagination": {"next": None}},
            )
        )
        page = client.runs.list()
        assert len(page) == 0
        assert list(page) == []

    @respx.mock
    def test_none_data_yields_nothing(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={"pagination": {"next": None}},
            )
        )
        page = client.runs.list()
        assert len(page) == 0
        assert list(page) == []


class TestSyncCursorPageNavigation:
    """Multi-page navigation: has_next_page, get_next_page, iter_pages, auto_paging_iter."""

    @respx.mock
    def test_has_next_page_true_when_next_cursor_present(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_1")],
                    "pagination": {"next": "run_2"},
                },
            )
        )
        page = client.runs.list()
        assert page.has_next_page() is True

    @respx.mock
    def test_has_next_page_false_when_no_next_cursor(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_1")],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.runs.list()
        assert page.has_next_page() is False

    @respx.mock
    def test_has_next_page_false_when_no_pagination(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [_run_item("run_1")]},
            )
        )
        page = client.runs.list()
        assert page.has_next_page() is False

    @respx.mock
    def test_get_next_page_fetches_with_cursor(self, client: Client) -> None:
        page1_route = respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_1")],
                    "pagination": {"next": "run_1"},
                },
            )
        )
        page = client.runs.list()
        assert page1_route.called

        page1_route.mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_2")],
                    "pagination": {"next": None},
                },
            )
        )
        next_page = page.get_next_page()
        assert next_page is not None
        assert next_page.data[0].id == "run_2"
        assert next_page.has_next_page() is False

    @respx.mock
    def test_get_next_page_returns_none_on_last_page(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_1")],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.runs.list()
        assert page.get_next_page() is None

    @respx.mock
    def test_auto_paging_iter_exhausts_all_pages(self, client: Client) -> None:
        call_count = 0

        def side_effect(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return httpx2.Response(
                    200,
                    json={
                        "data": [_run_item("run_1"), _run_item("run_2")],
                        "pagination": {"next": "run_2"},
                    },
                )
            if call_count == 2:
                return httpx2.Response(
                    200,
                    json={
                        "data": [_run_item("run_3")],
                        "pagination": {"next": None},
                    },
                )
            pytest.fail("Too many requests")

        respx.get("https://api.trigger.dev/api/v1/runs").mock(side_effect=side_effect)
        page = client.runs.list()
        all_items = list(page.auto_paging_iter())
        assert [item.id for item in all_items] == ["run_1", "run_2", "run_3"]

    @respx.mock
    def test_iter_pages_yields_all_pages(self, client: Client) -> None:
        call_count = 0

        def side_effect(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return httpx2.Response(
                    200,
                    json={
                        "data": [_run_item("run_1")],
                        "pagination": {"next": "run_1"},
                    },
                )
            if call_count == 2:
                return httpx2.Response(
                    200,
                    json={
                        "data": [_run_item("run_2")],
                        "pagination": {"next": "run_2"},
                    },
                )
            return httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_3")],
                    "pagination": {"next": None},
                },
            )

        respx.get("https://api.trigger.dev/api/v1/runs").mock(side_effect=side_effect)
        page = client.runs.list()
        pages = list(page.iter_pages())
        assert len(pages) == 3
        assert pages[0].data[0].id == "run_1"
        assert pages[1].data[0].id == "run_2"
        assert pages[2].data[0].id == "run_3"

    @respx.mock
    def test_auto_paging_iter_empty_first_page(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [], "pagination": {"next": None}},
            )
        )
        page = client.runs.list()
        assert list(page.auto_paging_iter()) == []


class TestSyncCursorPagePreservesFilters:
    """Verify that original filter kwargs are passed through on subsequent pages."""

    @respx.mock
    def test_next_page_preserves_status_filter(self, client: Client) -> None:
        call_count = 0

        def side_effect(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            url = str(request.url)
            assert "filter%5Bstatus%5D=COMPLETED" in url or "filter[status]=COMPLETED" in url
            if call_count == 1:
                return httpx2.Response(
                    200,
                    json={
                        "data": [_run_item("run_1")],
                        "pagination": {"next": "run_1"},
                    },
                )
            return httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_2")],
                    "pagination": {"next": None},
                },
            )

        respx.get("https://api.trigger.dev/api/v1/runs").mock(side_effect=side_effect)
        page = client.runs.list(status=["COMPLETED"])
        list(page.auto_paging_iter())
        assert call_count == 2


class TestSyncOffsetPageIteration:
    """Offset (page-number) pagination for schedules."""

    @respx.mock
    def test_iter_yields_data_items(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/schedules").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_schedule_item("sched_1")],
                    "pagination": {"currentPage": 1, "totalPages": 1, "count": 1},
                },
            )
        )
        page = client.schedules.list()
        assert isinstance(page, SyncOffsetPage)
        items = list(page)
        assert len(items) == 1
        assert items[0].id == "sched_1"

    @respx.mock
    def test_has_next_page_true_when_more_pages(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/schedules").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_schedule_item("sched_1")],
                    "pagination": {"currentPage": 1, "totalPages": 3, "count": 10},
                },
            )
        )
        page = client.schedules.list()
        assert page.has_next_page() is True

    @respx.mock
    def test_has_next_page_false_on_last_page(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/schedules").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_schedule_item("sched_1")],
                    "pagination": {"currentPage": 2, "totalPages": 2, "count": 5},
                },
            )
        )
        page = client.schedules.list()
        assert page.has_next_page() is False

    @respx.mock
    def test_auto_paging_iter_across_offset_pages(self, client: Client) -> None:
        call_count = 0

        def side_effect(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return httpx2.Response(
                    200,
                    json={
                        "data": [_schedule_item("sched_1")],
                        "pagination": {"currentPage": 1, "totalPages": 2, "count": 2},
                    },
                )
            return httpx2.Response(
                200,
                json={
                    "data": [_schedule_item("sched_2")],
                    "pagination": {"currentPage": 2, "totalPages": 2, "count": 2},
                },
            )

        respx.get("https://api.trigger.dev/api/v1/schedules").mock(side_effect=side_effect)
        page = client.schedules.list()
        all_items = list(page.auto_paging_iter())
        assert [item.id for item in all_items] == ["sched_1", "sched_2"]


class TestSyncCursorPageOtherResources:
    """Verify cursor pagination works across all cursor-based resources."""

    @respx.mock
    def test_sessions_list_returns_cursor_page(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/sessions").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_session_item("session_1")],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.sessions.list()
        assert isinstance(page, SyncCursorPage)
        assert page.data[0].id == "session_1"

    @respx.mock
    def test_errors_list_returns_cursor_page(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/errors").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [
                        {
                            "id": "err_1",
                            "fingerprint": "abc123",
                            "taskIdentifier": "my-task",
                            "errorType": "TypeError",
                            "errorMessage": "fail",
                            "status": "unresolved",
                            "count": 1,
                            "firstSeen": "2024-01-01T00:00:00Z",
                            "lastSeen": "2024-01-01T00:01:00Z",
                        }
                    ],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.errors.list()
        assert isinstance(page, SyncCursorPage)

    @respx.mock
    def test_bulk_actions_list_returns_cursor_page(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/bulk-actions").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.bulk_actions.list()
        assert isinstance(page, SyncCursorPage)

    @respx.mock
    def test_waitpoints_list_tokens_returns_cursor_page(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/waitpoints/tokens").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.waitpoints.list_tokens()
        assert isinstance(page, SyncCursorPage)

    @respx.mock
    def test_webhooks_list_deliveries_returns_cursor_page(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/webhooks/deliveries").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.webhooks.list_deliveries()
        assert isinstance(page, SyncCursorPage)


class TestAsyncCursorPageIteration:
    """Async cursor page iteration."""

    @respx.mock
    async def test_aiter_yields_data_items(self, async_client: AsyncClient) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_1"), _run_item("run_2")],
                    "pagination": {"next": None},
                },
            )
        )
        page = await async_client.runs.list()
        assert isinstance(page, AsyncCursorPage)
        items = [item async for item in page]
        assert len(items) == 2
        assert items[0].id == "run_1"

    @respx.mock
    async def test_async_auto_paging_iter(self, async_client: AsyncClient) -> None:
        call_count = 0

        def side_effect(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return httpx2.Response(
                    200,
                    json={
                        "data": [_run_item("run_1")],
                        "pagination": {"next": "run_1"},
                    },
                )
            return httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_2")],
                    "pagination": {"next": None},
                },
            )

        respx.get("https://api.trigger.dev/api/v1/runs").mock(side_effect=side_effect)
        page = await async_client.runs.list()
        all_items = [item async for item in page.auto_paging_iter()]
        assert [item.id for item in all_items] == ["run_1", "run_2"]

    @respx.mock
    async def test_async_get_next_page(self, async_client: AsyncClient) -> None:
        call_count = 0

        def side_effect(request: httpx2.Request) -> httpx2.Response:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return httpx2.Response(
                    200,
                    json={
                        "data": [_run_item("run_1")],
                        "pagination": {"next": "run_1"},
                    },
                )
            return httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_2")],
                    "pagination": {"next": None},
                },
            )

        respx.get("https://api.trigger.dev/api/v1/runs").mock(side_effect=side_effect)
        page = await async_client.runs.list()
        next_page = await page.get_next_page()
        assert next_page is not None
        assert next_page.data[0].id == "run_2"


class TestAsyncOffsetPageIteration:
    """Async offset page iteration for schedules."""

    @respx.mock
    async def test_async_schedules_returns_offset_page(self, async_client: AsyncClient) -> None:
        respx.get("https://api.trigger.dev/api/v1/schedules").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_schedule_item("sched_1")],
                    "pagination": {"currentPage": 1, "totalPages": 1, "count": 1},
                },
            )
        )
        page = await async_client.schedules.list()
        assert isinstance(page, AsyncOffsetPage)
        items = [item async for item in page]
        assert len(items) == 1


class TestDataAttributeBackwardCompat:
    """The .data attribute returns the same list as iteration."""

    @respx.mock
    def test_data_attribute_matches_iter(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/runs").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [_run_item("run_1")],
                    "pagination": {"next": None},
                },
            )
        )
        page = client.runs.list()
        assert page.data == list(page)
        assert page.data[0].id == "run_1"
