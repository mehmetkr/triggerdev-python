"""Tests for the Envvars resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import httpx2
import respx

from triggerdev.types.envvars import EnvVar, EnvVarValue, SucceedResponse

if TYPE_CHECKING:
    from triggerdev import Client

ENVVAR_JSON: dict[str, Any] = {"name": "SLACK_API_KEY", "value": "slack_123456"}
ENVVAR2_JSON: dict[str, Any] = {"name": "DATABASE_URL", "value": "postgres://localhost/db"}
SUCCEED_JSON: dict[str, Any] = {"success": True}


class TestEnvvarsList:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev").mock(
            return_value=httpx2.Response(200, json=[ENVVAR_JSON, ENVVAR2_JSON])
        )
        result = client.envvars.list("proj_abc", "dev")
        assert isinstance(result, list)
        assert len(result) == 2
        assert isinstance(result[0], EnvVar)
        assert result[0].name == "SLACK_API_KEY"
        assert result[1].name == "DATABASE_URL"
        assert route.called

    @respx.mock
    def test_list_empty(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev").mock(
            return_value=httpx2.Response(200, json=[])
        )
        result = client.envvars.list("proj_abc", "dev")
        assert result == []

    @respx.mock
    def test_list_url_encodes_path(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/projects/proj%2Fabc/envvars/dev").mock(
            return_value=httpx2.Response(200, json=[])
        )
        client.envvars.list("proj/abc", "dev")
        assert route.called


class TestEnvvarsCreate:
    @respx.mock
    def test_create(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        result = client.envvars.create("proj_abc", "dev", name="SLACK_API_KEY", value="slack_123456")
        assert isinstance(result, SucceedResponse)
        assert result.success is True
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["name"] == "SLACK_API_KEY"
        assert parsed["value"] == "slack_123456"

    @respx.mock
    def test_create_url_encodes_path(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/projects/proj%2Fabc/envvars/staging").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        client.envvars.create("proj/abc", "staging", name="KEY", value="val")
        assert route.called


class TestEnvvarsUpload:
    @respx.mock
    def test_upload_basic(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/import").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        result = client.envvars.upload(
            "proj_abc",
            "dev",
            variables=[EnvVar(name="KEY1", value="val1"), EnvVar(name="KEY2", value="val2")],
        )
        assert isinstance(result, SucceedResponse)
        assert result.success is True
        parsed = json.loads(route.calls[0].request.content)
        assert len(parsed["variables"]) == 2
        assert parsed["variables"][0]["name"] == "KEY1"

    @respx.mock
    def test_upload_with_override(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/import").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        client.envvars.upload(
            "proj_abc",
            "dev",
            variables=[EnvVar(name="KEY1", value="val1")],
            override=True,
        )
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["override"] is True

    @respx.mock
    def test_upload_without_override(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/import").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        client.envvars.upload(
            "proj_abc",
            "dev",
            variables=[EnvVar(name="KEY1", value="val1")],
        )
        parsed = json.loads(route.calls[0].request.content)
        assert "override" not in parsed


class TestEnvvarsRetrieve:
    @respx.mock
    def test_retrieve(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/SLACK_API_KEY").mock(
            return_value=httpx2.Response(200, json={"value": "slack_123456"})
        )
        result = client.envvars.retrieve("proj_abc", "dev", "SLACK_API_KEY")
        assert isinstance(result, EnvVarValue)
        assert result.value == "slack_123456"
        assert route.called

    @respx.mock
    def test_retrieve_url_encodes_name(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/MY%2FKEY").mock(
            return_value=httpx2.Response(200, json={"value": "val"})
        )
        client.envvars.retrieve("proj_abc", "dev", "MY/KEY")
        assert route.called


class TestEnvvarsDelete:
    @respx.mock
    def test_delete(self, client: Client) -> None:
        route = respx.delete("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/SLACK_API_KEY").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        result = client.envvars.delete("proj_abc", "dev", "SLACK_API_KEY")
        assert isinstance(result, SucceedResponse)
        assert result.success is True
        assert route.called

    @respx.mock
    def test_delete_url_encodes_name(self, client: Client) -> None:
        route = respx.delete("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/MY%2FKEY").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        client.envvars.delete("proj_abc", "dev", "MY/KEY")
        assert route.called


class TestEnvvarsUpdate:
    @respx.mock
    def test_update(self, client: Client) -> None:
        route = respx.put("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/SLACK_API_KEY").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        result = client.envvars.update("proj_abc", "dev", "SLACK_API_KEY", value="new_value")
        assert isinstance(result, SucceedResponse)
        assert result.success is True
        parsed = json.loads(route.calls[0].request.content)
        assert parsed["value"] == "new_value"

    @respx.mock
    def test_update_url_encodes_name(self, client: Client) -> None:
        route = respx.put("https://api.trigger.dev/api/v1/projects/proj_abc/envvars/dev/MY%2FKEY").mock(
            return_value=httpx2.Response(200, json=SUCCEED_JSON)
        )
        client.envvars.update("proj_abc", "dev", "MY/KEY", value="val")
        assert route.called
