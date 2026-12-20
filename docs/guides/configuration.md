# Configuration

## Authentication

The SDK reads your API key from the `TRIGGER_SECRET_KEY` environment variable by default:

```python
from triggerdev import Client

client = Client()  # uses TRIGGER_SECRET_KEY
```

You can also pass the key explicitly:

```python
client = Client(api_key="tr_dev_sk_...")
```

Resolution order: `api_key` parameter > `TRIGGER_SECRET_KEY` env var. If neither is set, the client raises `TriggerDevError` at construction time.

## Base URL

By default the SDK connects to `https://api.trigger.dev`. For self-hosted instances, set the `TRIGGER_API_URL` environment variable:

```bash
export TRIGGER_API_URL="https://trigger.your-company.com"
```

Or pass it directly:

```python
client = Client(base_url="https://trigger.your-company.com")
```

The legacy `TRIGGER_DEV_BASE_URL` environment variable is still supported as a fallback.

Resolution order: `base_url` parameter > `TRIGGER_API_URL` env var > `TRIGGER_DEV_BASE_URL` env var > `https://api.trigger.dev`.

## Timeouts

The default timeout configuration is:

| Component | Default |
|---|---|
| Connect | 5.0s |
| Read | 60.0s |
| Write | 10.0s |
| Pool | 10.0s |

Override at the client level:

```python
import httpx2

client = Client(timeout=httpx2.Timeout(connect=10.0, read=120.0, write=30.0, pool=10.0))
```

Override for a single request:

```python
run = client.runs.retrieve("run_123", timeout=httpx2.Timeout(read=120.0))
```

## Retries

Failed requests are retried automatically up to `max_retries` times (default 2). See the [Retries](retries.md) guide for details on which requests are retried and the backoff algorithm.

```python
client = Client(max_retries=5)
```

To disable retries:

```python
client = Client(max_retries=0)
```

## Context managers

Both `Client` and `AsyncClient` are context managers that close the underlying HTTP connection pool on exit:

```python
with Client() as client:
    run = client.runs.retrieve("run_123")
```

```python
async with AsyncClient() as client:
    run = await client.runs.retrieve("run_123")
```

You can also call `.close()` (or `await .close()`) explicitly instead of using `with`.
