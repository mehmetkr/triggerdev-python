# Error Handling

Every API error maps to a typed exception. The SDK raises specific exception classes based on the HTTP status code, so you can catch exactly the errors you care about.

## Exception hierarchy

```
TriggerDevError
├── APIError
│   ├── APIStatusError
│   │   ├── BadRequestError (400)
│   │   │   └── SessionExpiredError
│   │   ├── AuthenticationError (401)
│   │   ├── PermissionDeniedError (403)
│   │   ├── NotFoundError (404)
│   │   ├── ConflictError (409)
│   │   │   └── SessionClosedError
│   │   ├── ContentTooLargeError (413)
│   │   ├── UnprocessableEntityError (422)
│   │   ├── RateLimitError (429)
│   │   └── InternalServerError (500)
│   │       ├── HTTPNotImplementedError (501)
│   │       └── ServiceUnavailableError (503)
│   └── APIConnectionError
│       └── APITimeoutError
├── PollingTimeoutError
└── StreamingError
```

`SessionClosedError` and `SessionExpiredError` are raised by sessions resource methods when the session is in an invalid state.
`PollingTimeoutError` is raised by `runs.poll()` when the poll budget is exceeded, with `run_id`, `status`, and `elapsed` attributes.

## Status code mapping

| Status code | Exception class |
|---|---|
| 400 | `BadRequestError` |
| 401 | `AuthenticationError` |
| 403 | `PermissionDeniedError` |
| 404 | `NotFoundError` |
| 409 | `ConflictError` |
| 413 | `ContentTooLargeError` |
| 422 | `UnprocessableEntityError` |
| 429 | `RateLimitError` |
| 500 | `InternalServerError` |
| 501 | `HTTPNotImplementedError` |
| 503 | `ServiceUnavailableError` |

Status codes not in this table raise `APIStatusError` directly.

## Error attributes

All `APIStatusError` exceptions expose:

- `message`: the error message from the API response
- `status_code`: the HTTP status code
- `response`: the raw `httpx2.Response` object
- `body`: the parsed JSON response body (or `None`)
- `request`: the `httpx2.Request` that triggered the error

`APIConnectionError` and `APITimeoutError` expose `request` only (there is no response when the connection fails).

## Catching errors

Catch specific exceptions when you need to handle them differently:

```python
from triggerdev import Client, AuthenticationError, NotFoundError, RateLimitError

with Client() as client:
    try:
        run = client.runs.retrieve("run_nonexistent")
    except NotFoundError as e:
        print(f"Run not found: {e.message}")
    except AuthenticationError:
        print("Check your API key")
    except RateLimitError as e:
        print(f"Rate limited, retry after {e.retry_after}s")
```

Catch the base class when you want to handle all API errors uniformly:

```python
from triggerdev import Client, APIStatusError

with Client() as client:
    try:
        run = client.runs.retrieve("run_123")
    except APIStatusError as e:
        print(f"API error {e.status_code}: {e.message}")
```

Handle connection failures separately from API errors:

```python
from triggerdev import Client, APIStatusError, APIConnectionError, APITimeoutError

with Client() as client:
    try:
        run = client.runs.retrieve("run_123")
    except APITimeoutError:
        print("Request timed out")
    except APIConnectionError:
        print("Could not connect to the API")
    except APIStatusError as e:
        print(f"API returned {e.status_code}")
```

## Rate limit handling

`RateLimitError` has a `retry_after` property that returns the number of seconds to wait before retrying (parsed from the `retry-after` or `retry-after-ms` response header), or `None` if the server did not specify a delay:

```python
from triggerdev import Client, RateLimitError

with Client(max_retries=0) as client:
    try:
        client.tasks.trigger("my-task", payload={})
    except RateLimitError as e:
        if e.retry_after is not None:
            print(f"Wait {e.retry_after} seconds before retrying")
```

With the default retry configuration (`max_retries=2`), rate limit errors are retried automatically for all HTTP methods. See the [Retries](retries.md) guide for details.
