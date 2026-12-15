"""Type-level tests verified by pyright in CI and by pytest at runtime."""

from __future__ import annotations

from typing import TYPE_CHECKING, assert_type

from triggerdev import AsyncClient, Client
from triggerdev._protocols import AsyncTriggerDevClient, SyncTriggerDevClient
from triggerdev.resources.batches import AsyncBatches, Batches
from triggerdev.resources.bulk_actions import AsyncBulkActions, BulkActions
from triggerdev.resources.concurrency_limits import (
    AsyncConcurrencyLimits,
    ConcurrencyLimits,
)
from triggerdev.resources.dashboards import AsyncDashboards, Dashboards
from triggerdev.resources.deployments import AsyncDeployments, Deployments
from triggerdev.resources.envvars import AsyncEnvvars, Envvars
from triggerdev.resources.errors import AsyncErrors, Errors
from triggerdev.resources.query import AsyncQuery, Query
from triggerdev.resources.queues import AsyncQueues, Queues
from triggerdev.resources.runs import AsyncRuns, Runs
from triggerdev.resources.schedules import AsyncSchedules, Schedules
from triggerdev.resources.sessions import AsyncSessions, Sessions
from triggerdev.resources.tasks import AsyncTasks, Tasks
from triggerdev.resources.waitpoints import AsyncWaitpoints, Waitpoints
from triggerdev.resources.webhooks import AsyncWebhooks, Webhooks

if TYPE_CHECKING:
    from triggerdev._channels import SendResult


class TestSyncClientResourceTypes:
    def test_tasks(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.tasks, Tasks)

    def test_runs(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.runs, Runs)

    def test_schedules(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.schedules, Schedules)

    def test_batches(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.batches, Batches)

    def test_bulk_actions(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.bulk_actions, BulkActions)

    def test_concurrency_limits(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.concurrency_limits, ConcurrencyLimits)

    def test_dashboards(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.dashboards, Dashboards)

    def test_deployments(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.deployments, Deployments)

    def test_envvars(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.envvars, Envvars)

    def test_errors(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.errors, Errors)

    def test_query(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.query, Query)

    def test_queues(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.queues, Queues)

    def test_sessions(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.sessions, Sessions)

    def test_waitpoints(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.waitpoints, Waitpoints)

    def test_webhooks(self) -> None:
        with Client(api_key="sk_test") as client:
            assert_type(client.webhooks, Webhooks)


class TestAsyncClientResourceTypes:
    def test_tasks(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.tasks, AsyncTasks)

    def test_runs(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.runs, AsyncRuns)

    def test_schedules(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.schedules, AsyncSchedules)

    def test_batches(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.batches, AsyncBatches)

    def test_bulk_actions(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.bulk_actions, AsyncBulkActions)

    def test_concurrency_limits(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.concurrency_limits, AsyncConcurrencyLimits)

    def test_dashboards(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.dashboards, AsyncDashboards)

    def test_deployments(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.deployments, AsyncDeployments)

    def test_envvars(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.envvars, AsyncEnvvars)

    def test_errors(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.errors, AsyncErrors)

    def test_query(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.query, AsyncQuery)

    def test_queues(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.queues, AsyncQueues)

    def test_sessions(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.sessions, AsyncSessions)

    def test_waitpoints(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.waitpoints, AsyncWaitpoints)

    def test_webhooks(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert_type(client.webhooks, AsyncWebhooks)


class TestProtocolSatisfaction:
    def test_sync_client_satisfies_protocol(self) -> None:
        client = Client(api_key="sk_test")
        assert isinstance(client, SyncTriggerDevClient)
        assert_type(client, Client)
        client.close()

    def test_async_client_satisfies_protocol(self) -> None:
        client = AsyncClient(api_key="sk_test")
        assert isinstance(client, AsyncTriggerDevClient)
        assert_type(client, AsyncClient)


class TestSendResultTypedDict:
    def test_send_result_has_ok(self) -> None:
        result: SendResult = {"ok": True, "seq": 1}
        assert_type(result["ok"], bool)
        assert result["ok"] is True

    def test_send_result_has_seq(self) -> None:
        result: SendResult = {"ok": True, "seq": 42}
        assert_type(result["seq"], int)
        assert result["seq"] == 42


class TestProtocolExport:
    def test_protocols_importable_from_package(self) -> None:
        from triggerdev import AsyncTriggerDevClient as A
        from triggerdev import SyncTriggerDevClient as S

        assert S is not None
        assert A is not None
