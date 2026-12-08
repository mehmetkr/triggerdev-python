"""Integration tests: resource methods percent-encode path parameters."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import httpx2
import respx

if TYPE_CHECKING:
    from triggerdev import Client

RETRIEVE_RUN_RESPONSE: dict[str, Any] = {
    "id": "run/slash",
    "status": "COMPLETED",
    "taskIdentifier": "my-task",
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:01:00Z",
    "isTest": False,
    "attempts": [],
}

BATCH_JSON: dict[str, Any] = {
    "id": "batch/slash",
    "idempotencyKey": "key-1",
    "status": "PENDING",
    "createdAt": "2024-01-01T00:00:00Z",
    "runtimeEnvironmentId": "env_1",
}

BULK_ACTION_JSON: dict[str, Any] = {
    "id": "bulk/slash",
    "type": "CANCEL",
    "status": "PENDING",
    "counts": {"total": 10, "success": 0, "failure": 0},
    "createdAt": "2024-01-01T00:00:00Z",
}

ERROR_JSON: dict[str, Any] = {
    "id": "err/slash",
    "fingerprint": "fp_abc",
    "taskIdentifier": "my-task",
    "errorType": "TaskError",
    "errorMessage": "fail",
    "status": "unresolved",
    "count": 1,
    "firstSeen": "2024-01-01T00:00:00Z",
    "lastSeen": "2024-01-01T00:00:00Z",
    "affectedVersions": [],
}

SCHEDULE_JSON: dict[str, Any] = {
    "id": "sched/slash",
    "task": "my-task",
    "type": "IMPERATIVE",
    "active": True,
    "deduplicationKey": "dedup_1",
    "generator": {"type": "CRON", "expression": "0 0 * * *"},
    "timezone": "UTC",
}

SESSION_JSON: dict[str, Any] = {
    "id": "sess/slash",
    "type": "SEQUENCE",
    "status": "active",
    "taskIdentifier": "my-task",
    "tags": [],
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:00:00Z",
}

TOKEN_JSON: dict[str, Any] = {
    "id": "wp/slash",
    "status": "WAITING",
    "idempotencyKey": "idem-1",
    "tags": [],
    "url": "https://api.trigger.dev/waitpoints/wp_1234",
    "createdAt": "2024-01-01T00:00:00Z",
}

ENDPOINT_DETAIL_JSON: dict[str, Any] = {
    "id": "ep/slash",
    "declaredId": "my-webhook",
    "source": "MANUAL",
    "status": "active",
    "secretProvisioning": "provider",
    "secretSet": True,
    "tenantId": "tenant_1",
    "externalRef": "ext_ref_1",
    "url": "https://example.com/hook",
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:00:00Z",
    "subscribers": [],
    "setupPrompt": "",
}


def _raw_path(route: respx.Route) -> str:
    """Extract the raw URL path string from the first call to a route.

    Uses the raw_path from httpx2's URL to preserve percent-encoding,
    since httpx2.URL.path decodes percent-encoded characters.
    """
    url = route.calls[0].request.url
    return url.raw_path.decode("ascii").split("?")[0]


class TestRunsEncoding:
    @respx.mock
    def test_retrieve_encodes_slash_in_run_id(self, client: Client) -> None:
        route = respx.get(url__startswith="https://api.trigger.dev/api/v3/runs/").mock(
            return_value=httpx2.Response(200, json=RETRIEVE_RUN_RESPONSE)
        )
        client.runs.retrieve("run/slash")
        assert "%2F" in _raw_path(route), f"Expected encoded slash in {_raw_path(route)}"


class TestBatchesEncoding:
    @respx.mock
    def test_retrieve_encodes_slash_in_batch_id(self, client: Client) -> None:
        route = respx.get(url__startswith="https://api.trigger.dev/api/v1/batches/").mock(
            return_value=httpx2.Response(200, json=BATCH_JSON)
        )
        client.batches.retrieve("batch/slash")
        assert "%2F" in _raw_path(route), f"Expected encoded slash in {_raw_path(route)}"


class TestBulkActionsEncoding:
    @respx.mock
    def test_retrieve_encodes_slash_in_bulk_action_id(self, client: Client) -> None:
        route = respx.get(url__startswith="https://api.trigger.dev/api/v1/bulk-actions/").mock(
            return_value=httpx2.Response(200, json=BULK_ACTION_JSON)
        )
        client.bulk_actions.retrieve("bulk/slash")
        assert "%2F" in _raw_path(route), f"Expected encoded slash in {_raw_path(route)}"


class TestErrorsEncoding:
    @respx.mock
    def test_retrieve_encodes_slash_in_error_id(self, client: Client) -> None:
        route = respx.get(url__startswith="https://api.trigger.dev/api/v1/errors/").mock(
            return_value=httpx2.Response(200, json=ERROR_JSON)
        )
        client.errors.retrieve("err/slash")
        assert "%2F" in _raw_path(route), f"Expected encoded slash in {_raw_path(route)}"


class TestSchedulesEncoding:
    @respx.mock
    def test_retrieve_encodes_slash_in_schedule_id(self, client: Client) -> None:
        route = respx.get(url__startswith="https://api.trigger.dev/api/v1/schedules/").mock(
            return_value=httpx2.Response(200, json=SCHEDULE_JSON)
        )
        client.schedules.retrieve("sched/slash")
        assert "%2F" in _raw_path(route), f"Expected encoded slash in {_raw_path(route)}"


class TestSessionsEncoding:
    @respx.mock
    def test_retrieve_encodes_slash_in_session_id(self, client: Client) -> None:
        route = respx.get(url__startswith="https://api.trigger.dev/api/v1/sessions/").mock(
            return_value=httpx2.Response(200, json=SESSION_JSON)
        )
        client.sessions.retrieve("sess/slash")
        assert "%2F" in _raw_path(route), f"Expected encoded slash in {_raw_path(route)}"


class TestTasksEncoding:
    @respx.mock
    def test_trigger_encodes_slash_in_task_id(self, client: Client) -> None:
        route = respx.post(url__startswith="https://api.trigger.dev/api/v1/tasks/").mock(
            return_value=httpx2.Response(200, json={"id": "run_1234"})
        )
        client.tasks.trigger("my/task", payload={"x": 1})
        assert "%2F" in _raw_path(route), f"Expected encoded slash in {_raw_path(route)}"


class TestWaitpointsEncoding:
    @respx.mock
    def test_retrieve_token_encodes_slash_in_id(self, client: Client) -> None:
        route = respx.get(url__startswith="https://api.trigger.dev/api/v1/waitpoints/tokens/").mock(
            return_value=httpx2.Response(200, json=TOKEN_JSON)
        )
        client.waitpoints.retrieve_token("wp/slash")
        assert "%2F" in _raw_path(route), f"Expected encoded slash in {_raw_path(route)}"


class TestWebhooksEncoding:
    @respx.mock
    def test_retrieve_endpoint_encodes_slash_in_id(self, client: Client) -> None:
        route = respx.get(url__startswith="https://api.trigger.dev/api/v1/webhooks/endpoints/").mock(
            return_value=httpx2.Response(200, json=ENDPOINT_DETAIL_JSON)
        )
        client.webhooks.retrieve_endpoint("ep/slash")
        assert "%2F" in _raw_path(route), f"Expected encoded slash in {_raw_path(route)}"
