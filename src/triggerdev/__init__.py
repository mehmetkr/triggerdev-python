"""The first fully typed Python SDK for the Trigger.dev management API."""

from triggerdev._async_client import AsyncClient
from triggerdev._client import Client
from triggerdev._exceptions import (
    APIConnectionError,
    APIError,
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
    SessionClosedError,
    SessionExpiredError,
    StreamingError,
    TriggerDevError,
    UnprocessableEntityError,
)
from triggerdev._pagination import (
    AsyncCursorPage,
    AsyncOffsetPage,
    SyncCursorPage,
    SyncOffsetPage,
)
from triggerdev._protocols import AsyncTriggerDevClient, SyncTriggerDevClient
from triggerdev._timeout import Timeout
from triggerdev._version import __version__

__all__ = [
    "APIConnectionError",
    "APIError",
    "APIStatusError",
    "APITimeoutError",
    "AsyncClient",
    "AsyncCursorPage",
    "AsyncOffsetPage",
    "AsyncTriggerDevClient",
    "AuthenticationError",
    "BadRequestError",
    "Client",
    "ConflictError",
    "ContentTooLargeError",
    "HTTPNotImplementedError",
    "InternalServerError",
    "NotFoundError",
    "PermissionDeniedError",
    "RateLimitError",
    "ServiceUnavailableError",
    "SessionClosedError",
    "SessionExpiredError",
    "StreamingError",
    "SyncCursorPage",
    "SyncOffsetPage",
    "SyncTriggerDevClient",
    "Timeout",
    "TriggerDevError",
    "UnprocessableEntityError",
    "__version__",
]
