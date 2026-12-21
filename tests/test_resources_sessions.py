"""Tests for the Sessions resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import httpx2
import pytest
import respx

from triggerdev._exceptions import NotFoundError
from triggerdev._pagination import SyncCursorPage
from triggerdev.types.sessions import (
    CreatedSessionResponseBody,
    CreateSessionRequestBody,
    SessionObject,
    SessionTriggerConfig,
    UpdateSessionRequestBody,
)

if TYPE_CHECKING:
    from triggerdev import Client

SESSION_JSON = {
    "id": "session_1234",
    "type": "SEQUENCE",
    "status": "active",
    "taskIdentifier": "my-task",
    "tags": ["tag1"],
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-01-01T00:00:00Z",
}

CREATED_SESSION_JSON = {
    **SESSION_JSON,
    "runId": "run_1234",
    "publicAccessToken": "pat_1234",
    "isCached": False,
}


class TestSessionsCreate:
    @respx.mock
    def test_create(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/sessions").mock(
            return_value=httpx2.Response(200, json=CREATED_SESSION_JSON)
        )
        body = CreateSessionRequestBody(
            type="SEQUENCE",
            task_identifier="my-task",
            trigger_config=SessionTriggerConfig(base_payload={}),
        )
        result = client.sessions.create(body=body)
        assert isinstance(result, CreatedSessionResponseBody)
        assert result.id == "session_1234"
        sent = json.loads(route.calls[0].request.read())
        assert sent["type"] == "SEQUENCE"
        assert sent["taskIdentifier"] == "my-task"


class TestSessionsList:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/sessions").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [SESSION_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        result = client.sessions.list()
        assert isinstance(result, SyncCursorPage)
        assert len(result.data) == 1
        assert result.data[0].id == "session_1234"
        assert route.called

    @respx.mock
    def test_list_with_filters(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/sessions").mock(
            return_value=httpx2.Response(200, json={"data": []})
        )
        client.sessions.list(
            session_type=["SEQUENCE"],
            tags=["tag1", "tag2"],
            page_size=10,
        )
        url = str(route.calls[0].request.url)
        assert "filter%5Btype%5D" in url or "filter[type]" in url
        assert "filter%5Btags%5D" in url or "filter[tags]" in url
        assert "page%5Bsize%5D" in url or "page[size]" in url


class TestSessionsRetrieve:
    @respx.mock
    def test_retrieve(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/sessions/session_1234").mock(
            return_value=httpx2.Response(200, json=SESSION_JSON)
        )
        result = client.sessions.retrieve("session_1234")
        assert isinstance(result, SessionObject)
        assert result.id == "session_1234"

    @respx.mock
    def test_retrieve_not_found(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/sessions/session_bad").mock(
            return_value=httpx2.Response(404, json={"error": "Resource not found"})
        )
        with pytest.raises(NotFoundError):
            client.sessions.retrieve("session_bad")


class TestSessionsUpdate:
    @respx.mock
    def test_update(self, client: Client) -> None:
        route = respx.patch("https://api.trigger.dev/api/v1/sessions/session_1234").mock(
            return_value=httpx2.Response(200, json=SESSION_JSON)
        )
        body = UpdateSessionRequestBody(tags=["new-tag"])
        result = client.sessions.update("session_1234", body=body)
        assert isinstance(result, SessionObject)
        sent = json.loads(route.calls[0].request.read())
        assert sent["tags"] == ["new-tag"]


class TestSessionsCreateFlatKwargs:
    @respx.mock
    def test_flat_kwargs_sends_correct_body(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/sessions").mock(
            return_value=httpx2.Response(200, json=CREATED_SESSION_JSON)
        )
        config = SessionTriggerConfig(base_payload={"key": "val"})
        result = client.sessions.create(
            type="SEQUENCE",
            task_identifier="my-task",
            trigger_config=config,
            tags=["t1"],
        )
        assert isinstance(result, CreatedSessionResponseBody)
        sent = json.loads(route.calls[0].request.content)
        assert sent["type"] == "SEQUENCE"
        assert sent["taskIdentifier"] == "my-task"
        assert sent["triggerConfig"]["basePayload"] == {"key": "val"}
        assert sent["tags"] == ["t1"]

    def test_body_and_kwargs_raises_value_error(self, client: Client) -> None:
        body = CreateSessionRequestBody(
            type="SEQUENCE",
            task_identifier="my-task",
            trigger_config=SessionTriggerConfig(base_payload={}),
        )
        with pytest.raises(ValueError, match="Cannot pass both"):
            client.sessions.create(body=body, type="OTHER")


class TestSessionsUpdateFlatKwargs:
    @respx.mock
    def test_flat_kwargs_sends_correct_body(self, client: Client) -> None:
        route = respx.patch("https://api.trigger.dev/api/v1/sessions/session_1234").mock(
            return_value=httpx2.Response(200, json=SESSION_JSON)
        )
        client.sessions.update("session_1234", tags=["new-tag"], external_id="ext-1")
        sent = json.loads(route.calls[0].request.content)
        assert sent["tags"] == ["new-tag"]
        assert sent["externalId"] == "ext-1"


class TestSessionsCloseFlatKwargs:
    @respx.mock
    def test_flat_kwargs_sends_reason(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/sessions/session_1234/close").mock(
            return_value=httpx2.Response(200, json=SESSION_JSON)
        )
        client.sessions.close("session_1234", reason="done")
        sent = json.loads(route.calls[0].request.content)
        assert sent["reason"] == "done"


class TestSessionsClose:
    @respx.mock
    def test_close(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/sessions/session_1234/close").mock(
            return_value=httpx2.Response(200, json=SESSION_JSON)
        )
        result = client.sessions.close("session_1234")
        assert isinstance(result, SessionObject)
        assert route.called
