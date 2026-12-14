"""Tests for async Deployments resource."""

from __future__ import annotations

from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev._pagination import AsyncCursorPage
from triggerdev.types.deployments import (
    DeploymentDetailObject,
    LatestDeploymentObject,
    PromoteDeploymentResult,
)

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


class TestAsyncDeploymentsList:
    @respx.mock
    async def test_list_basic(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments").mock(
            return_value=httpx2.Response(
                200,
                json={
                    "data": [LIST_ITEM_JSON],
                    "pagination": {"next": "dep_1233"},
                },
            )
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.deployments.list()
        assert isinstance(result, AsyncCursorPage)
        assert len(result.data) == 1
        assert result.data[0].version == "20250228.1"
        assert route.called

    @respx.mock
    async def test_list_with_filters(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments").mock(
            return_value=httpx2.Response(200, json={"data": [], "pagination": {}})
        )
        async with AsyncClient(api_key="sk_test") as client:
            await client.deployments.list(status="DEPLOYED", period="7d")
        url = str(route.calls[0].request.url)
        assert "status=DEPLOYED" in url
        assert "period=7d" in url


class TestAsyncDeploymentsRetrieve:
    @respx.mock
    async def test_retrieve(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments/dep_1234").mock(
            return_value=httpx2.Response(200, json=DETAIL_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.deployments.retrieve("dep_1234")
        assert isinstance(result, DeploymentDetailObject)
        assert result.worker is not None
        assert route.called


class TestAsyncDeploymentsLatest:
    @respx.mock
    async def test_latest(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/deployments/latest").mock(
            return_value=httpx2.Response(200, json=LATEST_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.deployments.latest()
        assert isinstance(result, LatestDeploymentObject)
        assert result.id == "dep_5678"
        assert route.called


class TestAsyncDeploymentsPromote:
    @respx.mock
    async def test_promote(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/deployments/20250228.1/promote").mock(
            return_value=httpx2.Response(200, json=PROMOTE_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.deployments.promote("20250228.1")
        assert isinstance(result, PromoteDeploymentResult)
        assert result.version == "20250228.1"
        assert route.called
