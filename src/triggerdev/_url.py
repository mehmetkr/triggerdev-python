"""URL path parameter encoding."""

from __future__ import annotations

from urllib.parse import quote as _stdlib_quote


def quote(value: str) -> str:
    """Percent-encode a value for use in a URL path segment.

    Args:
        value: The raw string to encode.

    Returns:
        The percent-encoded string safe for path interpolation.
    """
    return _stdlib_quote(value, safe="")
