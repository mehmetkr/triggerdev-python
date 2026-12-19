"""Retry logic for Trigger.dev API requests."""

from __future__ import annotations

import random

DEFAULT_MAX_RETRIES = 2
DEFAULT_MAX_STREAM_RECONNECTS = 5
INITIAL_RETRY_DELAY = 0.5
MAX_RETRY_DELAY = 8.0
MAX_RETRY_AFTER = 60.0

_RETRYABLE_STATUS_CODES = {408, 429}

_IDEMPOTENT_METHODS = frozenset({"GET", "PUT", "DELETE", "HEAD", "OPTIONS"})


def is_retryable_method(method: str) -> bool:
    """Return True if the HTTP method is safe to retry."""
    return method.upper() in _IDEMPOTENT_METHODS


def is_retryable_request(method: str, status_code: int) -> bool:
    """Return True if retrying this request is safe.

    429 (rate limit) is always safe because the server rejected the request
    before execution. Other retryable statuses require an idempotent method.
    """
    if status_code == 429:
        return True
    return is_retryable_method(method)


def should_retry_status(status_code: int) -> bool:
    """Return True if the HTTP status code is retryable."""
    return status_code in _RETRYABLE_STATUS_CODES or status_code >= 500


def calculate_retry_delay(
    attempt: int,
    retry_after: float | None = None,
) -> float | None:
    """Return seconds to sleep, or None if the server-requested delay exceeds the cap."""
    if retry_after is not None and retry_after > MAX_RETRY_AFTER:
        return None
    if retry_after is not None and retry_after > 0:
        return retry_after
    jitter = 1.0 - 0.25 * random.random()
    delay: float = min(INITIAL_RETRY_DELAY * (2**attempt), MAX_RETRY_DELAY) * jitter
    return delay
