"""Tests for the Errors resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import httpx2
import respx

from triggerdev._pagination import SyncCursorPage
from triggerdev.types.errors import (
    ErrorObject,
)

if TYPE_CHECKING:
    from triggerdev import Client

ERROR_JSON = {
    "id": "err_1234",
    "fingerprint": "fp_abc123",
    "taskIdentifier": "my-task",
    "errorType": "TaskError",
    "errorMessage": "Task failed",
    "status": "unresolved",
    "count": 3,
    "firstSeen": "2024-01-01T00:00:00Z",
    "lastSeen": "2024-01-02T00:00:00Z",
    "affectedVersions": ["1.0.0"],
}


class TestErrorsList:
    @respx.mock
    def test_list_basic(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/errors").mock(
            return_value=httpx2.Response(
                200,
                json={"data": [ERROR_JSON], "pagination": {"next": None, "previous": None}},
            )
        )
        result = client.errors.list()
        assert isinstance(result, SyncCursorPage)
        assert route.called

    @respx.mock
    def test_list_with_filters(self, client: Client) -> None:
        route = respx.get("https://api.trigger.dev/api/v1/errors").mock(
            return_value=httpx2.Response(200, json={"data": []})
        )
        client.errors.list(
            task_identifier=["my-task"],
            status=["unresolved"],
            search="failed",
            page_size=10,
        )
        url = str(route.calls[0].request.url)
        assert "filter%5BtaskIdentifier%5D" in url or "filter[taskIdentifier]" in url
        assert "filter%5Bstatus%5D" in url or "filter[status]" in url
        assert "filter%5Bsearch%5D" in url or "filter[search]" in url
        assert "page%5Bsize%5D" in url or "page[size]" in url


class TestErrorsRetrieve:
    @respx.mock
    def test_retrieve(self, client: Client) -> None:
        respx.get("https://api.trigger.dev/api/v1/errors/err_1234").mock(
            return_value=httpx2.Response(200, json=ERROR_JSON)
        )
        result = client.errors.retrieve("err_1234")
        assert isinstance(result, ErrorObject)
        assert result.id == "err_1234"


class TestErrorsResolve:
    @respx.mock
    def test_resolve_no_body(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/errors/err_1234/resolve").mock(
            return_value=httpx2.Response(200, json={**ERROR_JSON, "status": "resolved"})
        )
        result = client.errors.resolve("err_1234")
        assert isinstance(result, ErrorObject)
        sent = json.loads(route.calls[0].request.read())
        assert sent == {}

    @respx.mock
    def test_resolve_with_body(self, client: Client) -> None:
        from triggerdev.types.errors import ResolveErrorBody

        route = respx.post("https://api.trigger.dev/api/v1/errors/err_1234/resolve").mock(
            return_value=httpx2.Response(200, json={**ERROR_JSON, "status": "resolved"})
        )
        body = ResolveErrorBody(resolved_in_version="1.0.0")
        result = client.errors.resolve("err_1234", body=body)
        assert isinstance(result, ErrorObject)
        sent = json.loads(route.calls[0].request.read())
        assert sent["resolvedInVersion"] == "1.0.0"


class TestErrorsIgnore:
    @respx.mock
    def test_ignore(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/errors/err_1234/ignore").mock(
            return_value=httpx2.Response(200, json={**ERROR_JSON, "status": "ignored"})
        )
        result = client.errors.ignore("err_1234")
        assert isinstance(result, ErrorObject)
        assert route.called


class TestErrorsUnresolve:
    @respx.mock
    def test_unresolve(self, client: Client) -> None:
        route = respx.post("https://api.trigger.dev/api/v1/errors/err_1234/unresolve").mock(
            return_value=httpx2.Response(200, json={**ERROR_JSON, "status": "unresolved"})
        )
        result = client.errors.unresolve("err_1234")
        assert isinstance(result, ErrorObject)
        assert route.called
