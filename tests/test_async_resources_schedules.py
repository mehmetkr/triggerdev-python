"""Tests for async Schedules resource."""

from __future__ import annotations

from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev.types.schedules import (
    GetTimezonesResult,
    ListSchedulesResult,
    ScheduleObject,
)

SCHEDULE_JSON: dict[str, Any] = {
    "id": "sched_1234",
    "task": "my-task",
    "type": "IMPERATIVE",
    "active": True,
    "deduplicationKey": "dedup_1",
    "generator": {"type": "CRON", "expression": "0 0 * * *"},
    "timezone": "UTC",
}


class TestAsyncSchedulesList:
    @respx.mock
    async def test_list_basic(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/schedules").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [SCHEDULE_JSON], "pagination": {"currentPage": 1, "totalPages": 1, "count": 1}},
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.schedules.list()
        assert isinstance(result, ListSchedulesResult)
        assert result.data is not None
        assert len(result.data) == 1
        assert result.data[0].id == "sched_1234"
        assert route.called


class TestAsyncSchedulesCreate:
    @respx.mock
    async def test_create(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/schedules").mock(
            return_value=httpx2.Response(200, json=SCHEDULE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.schedules.create(
                task="my-task",
                cron="0 0 * * *",
                deduplication_key="dedup_1",
                timezone="UTC",
            )
        assert isinstance(result, ScheduleObject)
        assert result.id == "sched_1234"


class TestAsyncSchedulesRetrieve:
    @respx.mock
    async def test_retrieve(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/schedules/sched_1234").mock(
            return_value=httpx2.Response(200, json=SCHEDULE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.schedules.retrieve("sched_1234")
        assert isinstance(result, ScheduleObject)
        assert result.id == "sched_1234"


class TestAsyncSchedulesUpdate:
    @respx.mock
    async def test_update(self) -> None:
        respx.put("https://api.trigger.dev/api/v1/schedules/sched_1234").mock(
            return_value=httpx2.Response(200, json=SCHEDULE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.schedules.update(
                "sched_1234",
                task="my-task",
                cron="0 12 * * *",
            )
        assert isinstance(result, ScheduleObject)


class TestAsyncSchedulesDelete:
    @respx.mock
    async def test_delete(self) -> None:
        route = respx.delete("https://api.trigger.dev/api/v1/schedules/sched_1234").mock(
            return_value=httpx2.Response(200)
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.schedules.delete("sched_1234")
        assert route.called


class TestAsyncSchedulesActivateDeactivate:
    @respx.mock
    async def test_activate(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/schedules/sched_1234/activate").mock(
            return_value=httpx2.Response(200, json={**SCHEDULE_JSON, "active": True})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.schedules.activate("sched_1234")
        assert isinstance(result, ScheduleObject)
        assert result.active is True

    @respx.mock
    async def test_deactivate(self) -> None:
        respx.post("https://api.trigger.dev/api/v1/schedules/sched_1234/deactivate").mock(
            return_value=httpx2.Response(200, json={**SCHEDULE_JSON, "active": False})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.schedules.deactivate("sched_1234")
        assert isinstance(result, ScheduleObject)
        assert result.active is False


class TestAsyncSchedulesTimezones:
    @respx.mock
    async def test_timezones(self) -> None:
        respx.get("https://api.trigger.dev/api/v1/timezones").mock(
            return_value=httpx2.Response(200, json={"timezones": ["UTC", "America/New_York"]})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.schedules.timezones()
        assert isinstance(result, GetTimezonesResult)
        assert result.timezones is not None
        assert "UTC" in result.timezones
