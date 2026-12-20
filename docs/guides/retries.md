# Retries

The SDK automatically retries failed requests with exponential backoff and jitter on transient errors.

## Which requests are retried

The retry policy depends on the HTTP method and the type of failure:

| Failure type | GET, PUT, DELETE, HEAD, OPTIONS | POST, PATCH |
|---|---|---|
| 429 (rate limit) | Retried | Retried |
| 408 (request timeout) | Retried | Not retried |
| 5xx (server error) | Retried | Not retried |
| Connection error | Retried | Not retried |
| Read/write timeout | Retried | Not retried |

Rate limit responses (429) are retried for all HTTP methods because the server rejects the request before execution, making the retry safe regardless of method. Other transient errors may have partially executed the request, so only idempotent methods are retried.

## Retryable status codes

The following HTTP status codes are considered retryable:

- **408** Request Timeout
- **429** Too Many Requests
- **500** and above (all server errors)

## Backoff algorithm

Retries use exponential backoff with jitter:

- Initial delay: 0.5 seconds
- Multiplier: 2x per attempt (0.5s, 1s, 2s, 4s, ...)
- Maximum delay: 8 seconds
- Jitter: randomized to avoid thundering herd

If the server sends a `retry-after` or `retry-after-ms` header, the SDK uses that value instead of the calculated delay.

## Configuration

Set the maximum number of retries at the client level (default is 2):

```python
from triggerdev import Client

client = Client(max_retries=5)
```

Disable retries entirely:

```python
client = Client(max_retries=0)
```

With the default of 2 retries, a request that consistently fails will be attempted up to 3 times total (1 initial + 2 retries).
