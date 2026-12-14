"""Tests for the Deployments resource."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import httpx2
import respx

from triggerdev._pagination import SyncCursorPage
from triggerdev.types.deployments import (
    DeploymentDetailObject,
    LatestDeploymentObject,
    PromoteDeploymentResult,
)

if TYPE_CHECKING:
    from triggerdev import Client

LIST_ITEM_JSON: dict[str, Any] = {
    "id": "dep_1234",
    "createdAt": "2025-02-28T10:00:00Z",
    "shortCode": "abc",
    "version": "20250228.1",
    "runtime": "node",
    "runtimeVersion": "20.11.0",
    "status": "DEPLOYED",
    "deployedAt": "2025-02-28T10:05:00Z",
    "git": {"branch": "main", "commit": "abc123"},
    "error": None,
    "externalId": "ext_001",
}

DETAIL_JSON: dict[str, Any] = {
    "id": "dep_1234",
    "status": "DEPLOYED",
    "contentHash": "sha256:abc123",
    "shortCode": "abc",
    "version": "20250228.1",
    "imageReference": "registry.trigger.dev/proj:abc",
    "imagePlatform": "linux/amd64",
    "externalId": "ext_001",
    "externalBuildData": None,
    "errorData": None,
    "worker": {
        "id": "worker_1",
        "version": "20250228.1",
        "tasks": [{"id": "task_1", "slug": "my-task", "filePath": "src/trigger/my-task.ts", "exportName": "myTask"}],
    },
}

LATEST_JSON: dict[str, Any] = {
    "id": "dep_5678",
    "status": "DEPLOYED",
    "contentHash": "sha256:def456",
    "shortCode": "xyz",
    "version": "20250301.1",
    "imageReference": "registry.trigger.dev/proj:xyz",
    "errorData": None,
}

PROMOTE_JSON: dict[str, Any] = {
    "id": "dep_1234",
    "version": "20250228.1",
    "shortCode": "abc",
}


class TestDeploymentsList:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [LIST_ITEM_JSON],
                    "pagination": {"next": "dep_1233"},
                },
            )
        )
        result = client.deployments.list()
        assert isinstance(result, SyncCursorPage)
        assert len(result.data) == 1
        assert result.data[0].id == "dep_1234"
        assert result.data[0].version == "20250228.1"
        assert result.has_next_page()
        assert route.called

    @respx.mock
    def test_list_with_pagination_params(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        client.deployments.list(page_after="dep_1233", page_size=50)
        url = str(route.calls[0].request.url)
        assert "page%5Bafter%5D=dep_1233" in url or "page[after]=dep_1233" in url
        assert "page%5Bsize%5D=50" in url or "page[size]=50" in url

    @respx.mock
    def test_list_with_filters(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        client.deployments.list(
            status="DEPLOYED",
            period="7d",
            from_date="2025-02-01T00:00:00Z",
            to_date="2025-02-28T23:59:59Z",
        )
        url = str(route.calls[0].request.url)
        assert "status=DEPLOYED" in url
        assert "period=7d" in url
        assert "from=2025-02-01" in url
        assert "to=2025-02-28" in url

    @respx.mock
    def test_list_nullable_data(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/deployments").mock(
            return_value=httpx2.Response(200, json={"data": None, "pagination": None})
        )
        result = client.deployments.list()
        assert result.data == []

    @respx.mock
    def test_list_no_next_page(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/deployments").mock(
            return_value=httpx2.Response(200, json={"data": [LIST_ITEM_JSON], "pagination": {}})
        )
        result = client.deployments.list()
        assert not result.has_next_page()


class TestDeploymentsRetrieve:
    @respx.mock
    def test_retrieve(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments/dep_1234").mock(
            return_value=httpx2.Response(200, json=DETAIL_JSON)
        )
        result = client.deployments.retrieve("dep_1234")
        assert isinstance(result, DeploymentDetailObject)
        assert result.id == "dep_1234"
        assert result.content_hash == "sha256:abc123"
        assert result.worker is not None
        assert result.worker.tasks is not None
        assert len(result.worker.tasks) == 1
        assert result.worker.tasks[0].slug == "my-task"
        assert route.called

    @respx.mock
    def test_retrieve_url_encodes_path(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments/dep%2F1234").mock(
            return_value=httpx2.Response(200, json=DETAIL_JSON)
        )
        client.deployments.retrieve("dep/1234")
        assert route.called


class TestDeploymentsLatest:
    @respx.mock
    def test_latest(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments/latest").mock(
            return_value=httpx2.Response(200, json=LATEST_JSON)
        )
        result = client.deployments.latest()
        assert isinstance(result, LatestDeploymentObject)
        assert result.id == "dep_5678"
        assert result.version == "20250301.1"
        assert route.called


class TestDeploymentsPromote:
    @respx.mock
    def test_promote(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/deployments/20250228.1/promote").mock(
            return_value=httpx2.Response(200, json=PROMOTE_JSON)
        )
        result = client.deployments.promote("20250228.1")
        assert isinstance(result, PromoteDeploymentResult)
        assert result.id == "dep_1234"
        assert result.version == "20250228.1"
        assert route.called

    @respx.mock
    def test_promote_url_encodes_path(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/deployments/2025%2F02.1/promote").mock(
            return_value=httpx2.Response(200, json=PROMOTE_JSON)
        )
        client.deployments.promote("2025/02.1")
        assert route.called
