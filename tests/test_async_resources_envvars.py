"""Tests for async Envvars resource."""

from __future__ import annotations

import json
from typing import Any

import httpx2
import respx

from triggerdev import AsyncClient
from triggerdev.types.envvars import EnvVar, EnvVarValue, SucceedResponse

ENVVAR_JSON: dict[str, Any] = {"name": "SLACK_API_KEY", "value": "slack_123456"}
SUCCEED_JSON: dict[str, Any] = {"success": True}


class TestAsyncEnvvarsList:
    @respx.mock
    async def test_list_basic(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev").mock(
            return_value=httpx2.Response(200, json=[ENVVAR_JSON])
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.envvars.list("proj_abc", "dev")
        assert isinstance(result, list)
        assert len(result) == 1
        assert isinstance(result[0], EnvVar)
        assert route.called


class TestAsyncEnvvarsCreate:
    @respx.mock
    async def test_create(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.envvars.create("proj_abc", "dev", name="KEY", value="val")
        assert isinstance(result, SucceedResponse)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["name"] == "KEY"


class TestAsyncEnvvarsUpload:
    @respx.mock
    async def test_upload(self) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/import").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.envvars.upload("proj_abc", "dev", variables=[EnvVar(name="KEY", value="val")])
        assert isinstance(result, SucceedResponse)
        parsed = json.loads(route.calls[0].request.content)
        assert len(parsed["variables"]) == 1


class TestAsyncEnvvarsRetrieve:
    @respx.mock
    async def test_retrieve(self) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/KEY").mock(
            return_value=httpx2.Response(200, json={"value": "val"})
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.envvars.retrieve("proj_abc", "dev", "KEY")
        assert isinstance(result, EnvVarValue)
        assert result.value == "val"
        assert route.called


class TestAsyncEnvvarsDelete:
    @respx.mock
    async def test_delete(self) -> None:
        route = respx.delete("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/KEY").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.envvars.delete("proj_abc", "dev", "KEY")
        assert isinstance(result, SucceedResponse)
        assert route.called


class TestAsyncEnvvarsUpdate:
    @respx.mock
    async def test_update(self) -> None:
        route = respx.put("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/KEY").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        async with AsyncClient(api_key="sk_test") as client:
            result = await client.envvars.update("proj_abc", "dev", "KEY", value="new_val")
        assert isinstance(result, SucceedResponse)
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["value"] == "new_val"
