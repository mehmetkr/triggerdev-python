"""Base HTTP client for Trigger.dev API."""

from __future__ import annotations

import asyncio
import logging
import os
import time
from typing import Any, TypeVar, cast, overload

import httpx2
from pydantic import BaseModel

from triggerdev._exceptions import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    ConflictError,
    ContentTooLargeError,
    HTTPNotImplementedError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ServiceUnavailableError,
    TriggerDevError,
    UnprocessableEntityError,
)
from triggerdev._retry import (
    DEFAULT_MAX_RETRIES,
    calculate_retry_delay,
    is_retryable_method,
    is_retryable_request,
    should_retry_status,
)

logger = logging.getLogger("triggerdev")

DEFAULT_BASE_URL = "https://api.trigger.dev"
DEFAULT_TIMEOUT = httpx2.Timeout(connect=5.0, read=60.0, write=10.0, pool=10.0)


_ModelT = TypeVar("_ModelT", bound=BaseModel)


class _SentinelType:
    pass


RAW = _SentinelType()


class BaseClient:
    """Shared HTTP client logic for the Trigger.dev API."""

    api_key: str
    base_url: str
    timeout: httpx2.Timeout
    max_retries: int

    _client: httpx2.Client
    _owns_client: bool

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
        max_retries: int | None = None,
        http_client: httpx2.Client | None = None,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        resolved_key = api_key or os.environ.get("TRIGGER_SECRET_KEY")
        if not resolved_key:
            raise TriggerDevError(
                "The API key must be provided as the `api_key` argument or the TRIGGER_SECRET_KEY environment variable."
            )
        self.api_key = resolved_key

        resolved_url = (
            base_url or os.environ.get("TRIGGER_API_URL") or os.environ.get("TRIGGER_DEV_BASE_URL") or DEFAULT_BASE_URL
        )
        self.base_url = resolved_url.rstrip("/")

        if timeout is None:
            self.timeout = DEFAULT_TIMEOUT
        elif isinstance(timeout, (int, float)):
            self.timeout = httpx2.Timeout(float(timeout))
        else:
            self.timeout = timeout

        self.max_retries = max_retries if max_retries is not None else DEFAULT_MAX_RETRIES

        self._default_headers = default_headers or {}

        if http_client is not None:
            self._client = http_client
            self._owns_client = False
        else:
            self._client = httpx2.Client(timeout=self.timeout, follow_redirects=True)
            self._owns_client = True

    @overload
    def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[_ModelT],
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> _ModelT: ...

    @overload
    def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: None,
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> None: ...

    @overload
    def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: _SentinelType,
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> dict[str, Any]: ...

    def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[_ModelT] | _SentinelType | None = None,
        body: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        auth_required: bool = True,
        max_retries: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> _ModelT | dict[str, Any] | None:
        url = f"{self.base_url}{path}"
        retries = max_retries if max_retries is not None else self.max_retries

        headers: dict[str, str] = {
            "accept": "application/json",
            **self._default_headers,
        }
        if auth_required:
            headers["authorization"] = f"Bearer {self.api_key}"
        if body is not None:
            headers["content-type"] = "application/json"

        request_kwargs: dict[str, Any] = {
            "json": body,
            "params": params,
            "headers": headers,
        }
        if timeout is not None:
            request_kwargs["timeout"] = timeout

        for attempt in range(retries + 1):
            response: httpx2.Response | None = None
            try:
                response = self._client.request(
                    method,
                    url,
                    **request_kwargs,
                )
            except httpx2.TimeoutException as exc:
                if attempt >= retries or not is_retryable_method(method):
                    raise APITimeoutError(request=httpx2.Request(method, url)) from exc
                logger.debug("Retry %d/%d after timeout on %s %s", attempt + 1, retries, method, path)
                delay = calculate_retry_delay(attempt)
                if delay is not None:
                    time.sleep(delay)
                continue
            except httpx2.TransportError as exc:
                if attempt >= retries or not is_retryable_method(method):
                    raise APIConnectionError(request=httpx2.Request(method, url)) from exc
                logger.debug("Retry %d/%d after connection error on %s %s", attempt + 1, retries, method, path)
                delay = calculate_retry_delay(attempt)
                if delay is not None:
                    time.sleep(delay)
                continue

            if (
                not response.is_success
                and should_retry_status(response.status_code)
                and is_retryable_request(method, response.status_code)
                and attempt < retries
            ):
                retry_after = self._make_status_error(response).retry_after
                delay = calculate_retry_delay(attempt, retry_after=retry_after)
                if delay is None:
                    raise self._make_status_error(response)
                logger.debug(
                    "Retry %d/%d after HTTP %d on %s %s",
                    attempt + 1,
                    retries,
                    response.status_code,
                    method,
                    path,
                )
                time.sleep(delay)
                continue

            if not response.is_success:
                raise self._make_status_error(response)

            if cast_to is None:
                return None

            data: dict[str, Any] = response.json()

            if isinstance(cast_to, _SentinelType):
                return data

            return cast_to.model_validate(data)

        raise AssertionError("unreachable")

    @staticmethod
    def _make_status_error(response: httpx2.Response) -> APIStatusError:
        body: dict[str, Any] | None
        try:
            raw: object = response.json()
            body = cast("dict[str, Any]", raw) if isinstance(raw, dict) else None
        except Exception:
            body = None

        if body is not None:
            message = str(body.get("error", response.reason_phrase))
        else:
            message = response.reason_phrase or f"HTTP {response.status_code}"

        status_to_exc: dict[int, type[APIStatusError]] = {
            400: BadRequestError,
            401: AuthenticationError,
            403: PermissionDeniedError,
            404: NotFoundError,
            409: ConflictError,
            413: ContentTooLargeError,
            422: UnprocessableEntityError,
            429: RateLimitError,
            500: InternalServerError,
            501: HTTPNotImplementedError,
            503: ServiceUnavailableError,
        }

        exc_cls = status_to_exc.get(response.status_code, APIStatusError)
        return exc_cls(message, response=response, body=body)

    @property
    def is_closed(self) -> bool:
        return self._client.is_closed

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> BaseClient:
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()


class AsyncBaseClient:
    """Shared async HTTP client logic for the Trigger.dev API."""

    api_key: str
    base_url: str
    timeout: httpx2.Timeout
    max_retries: int

    _client: httpx2.AsyncClient
    _owns_client: bool

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: float | httpx2.Timeout | None = None,
        max_retries: int | None = None,
        http_client: httpx2.AsyncClient | None = None,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        resolved_key = api_key or os.environ.get("TRIGGER_SECRET_KEY")
        if not resolved_key:
            raise TriggerDevError(
                "The API key must be provided as the `api_key` argument or the TRIGGER_SECRET_KEY environment variable."
            )
        self.api_key = resolved_key

        resolved_url = (
            base_url or os.environ.get("TRIGGER_API_URL") or os.environ.get("TRIGGER_DEV_BASE_URL") or DEFAULT_BASE_URL
        )
        self.base_url = resolved_url.rstrip("/")

        if timeout is None:
            self.timeout = DEFAULT_TIMEOUT
        elif isinstance(timeout, (int, float)):
            self.timeout = httpx2.Timeout(float(timeout))
        else:
            self.timeout = timeout

        self.max_retries = max_retries if max_retries is not None else DEFAULT_MAX_RETRIES

        self._default_headers = default_headers or {}

        if http_client is not None:
            self._client = http_client
            self._owns_client = False
        else:
            self._client = httpx2.AsyncClient(timeout=self.timeout, follow_redirects=True)
            self._owns_client = True

    @overload
    async def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[_ModelT],
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> _ModelT: ...

    @overload
    async def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: None,
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> None: ...

    @overload
    async def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: _SentinelType,
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> dict[str, Any]: ...

    async def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[_ModelT] | _SentinelType | None = None,
        body: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        auth_required: bool = True,
        max_retries: int | None = None,
        timeout: float | httpx2.Timeout | None = None,
    ) -> _ModelT | dict[str, Any] | None:
        url = f"{self.base_url}{path}"
        retries = max_retries if max_retries is not None else self.max_retries

        headers: dict[str, str] = {
            "accept": "application/json",
            **self._default_headers,
        }
        if auth_required:
            headers["authorization"] = f"Bearer {self.api_key}"
        if body is not None:
            headers["content-type"] = "application/json"

        request_kwargs: dict[str, Any] = {
            "json": body,
            "params": params,
            "headers": headers,
        }
        if timeout is not None:
            request_kwargs["timeout"] = timeout

        for attempt in range(retries + 1):
            response: httpx2.Response | None = None
            try:
                response = await self._client.request(
                    method,
                    url,
                    **request_kwargs,
                )
            except httpx2.TimeoutException as exc:
                if attempt >= retries or not is_retryable_method(method):
                    raise APITimeoutError(request=httpx2.Request(method, url)) from exc
                logger.debug("Retry %d/%d after timeout on %s %s", attempt + 1, retries, method, path)
                delay = calculate_retry_delay(attempt)
                if delay is not None:
                    await asyncio.sleep(delay)
                continue
            except httpx2.TransportError as exc:
                if attempt >= retries or not is_retryable_method(method):
                    raise APIConnectionError(request=httpx2.Request(method, url)) from exc
                logger.debug("Retry %d/%d after connection error on %s %s", attempt + 1, retries, method, path)
                delay = calculate_retry_delay(attempt)
                if delay is not None:
                    await asyncio.sleep(delay)
                continue

            if (
                not response.is_success
                and should_retry_status(response.status_code)
                and is_retryable_request(method, response.status_code)
                and attempt < retries
            ):
                retry_after = self._make_status_error(response).retry_after
                delay = calculate_retry_delay(attempt, retry_after=retry_after)
                if delay is None:
                    raise self._make_status_error(response)
                logger.debug(
                    "Retry %d/%d after HTTP %d on %s %s",
                    attempt + 1,
                    retries,
                    response.status_code,
                    method,
                    path,
                )
                await asyncio.sleep(delay)
                continue

            if not response.is_success:
                raise self._make_status_error(response)

            if cast_to is None:
                return None

            data: dict[str, Any] = response.json()

            if isinstance(cast_to, _SentinelType):
                return data

            return cast_to.model_validate(data)

        raise AssertionError("unreachable")

    @staticmethod
    def _make_status_error(response: httpx2.Response) -> APIStatusError:
        return BaseClient._make_status_error(response)  # pyright: ignore[reportPrivateUsage]

    @property
    def is_closed(self) -> bool:
        return self._client.is_closed

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> AsyncBaseClient:
        return self

    async def __aexit__(self, *_args: object) -> None:
        await self.aclose()


class SyncAPIResource:
    """Base for sync resource classes."""

    _client: BaseClient

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    @overload
    def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[_ModelT],
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> _ModelT: ...

    @overload
    def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: None,
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> None: ...

    @overload
    def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: _SentinelType,
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> dict[str, Any]: ...

    def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[_ModelT] | _SentinelType | None = None,
        body: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        auth_required: bool = True,
        timeout: float | httpx2.Timeout | None = None,
    ) -> _ModelT | dict[str, Any] | None:
        return self._client._request(  # pyright: ignore[reportPrivateUsage]
            method,
            path,
            cast_to=cast_to,
            body=body,
            params=params,
            auth_required=auth_required,
            timeout=timeout,
        )


class AsyncAPIResource:
    """Base for async resource classes."""

    _client: AsyncBaseClient

    def __init__(self, client: AsyncBaseClient) -> None:
        self._client = client

    @overload
    async def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[_ModelT],
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> _ModelT: ...

    @overload
    async def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: None,
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> None: ...

    @overload
    async def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: _SentinelType,
        body: dict[str, Any] | None = ...,
        params: dict[str, Any] | None = ...,
        auth_required: bool = ...,
        timeout: float | httpx2.Timeout | None = ...,
    ) -> dict[str, Any]: ...

    async def _request(
        self,
        method: str,
        path: str,
        *,
        cast_to: type[_ModelT] | _SentinelType | None = None,
        body: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        auth_required: bool = True,
        timeout: float | httpx2.Timeout | None = None,
    ) -> _ModelT | dict[str, Any] | None:
        return await self._client._request(  # pyright: ignore[reportPrivateUsage]
            method,
            path,
            cast_to=cast_to,
            body=body,
            params=params,
            auth_required=auth_required,
            timeout=timeout,
        )
