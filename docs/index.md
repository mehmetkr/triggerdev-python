# triggerdev-python

The first fully typed Python SDK for the Trigger.dev management API.

## Installation

```bash
pip install triggerdev
```

## Quick Start

```python
from triggerdev import Client

client = Client(api_key="tr_dev_...")

# Trigger a task
response = client.tasks.trigger(
    task_id="my-task",
    payload={"key": "value"},
)

# List runs with pagination
page = client.runs.list(page_size=10)
for run in page:
    print(run.id, run.status)

# Auto-page through all results
for run in client.runs.list().auto_paging_iter():
    print(run.id)
```

### Async Usage

```python
from triggerdev import AsyncClient

async with AsyncClient(api_key="tr_dev_...") as client:
    page = await client.runs.list(page_size=10)
    async for run in page:
        print(run.id, run.status)
```

## Guides

- [Configuration](guides/configuration.md): authentication, base URL, timeouts, retries
- [Retries](guides/retries.md): automatic retry policy, backoff algorithm, configuration
- [Error Handling](guides/error-handling.md): exception hierarchy, status code mapping, catching errors
- [Versioning and Python support](https://github.com/mehmetkr/triggerdev-python/blob/main/VERSIONING.md)
- [Migration guide](https://github.com/mehmetkr/triggerdev-python/blob/main/MIGRATION.md)
- [Examples](https://github.com/mehmetkr/triggerdev-python/tree/main/examples)

## API Reference

- [Client](reference/client.md)
- [Resources](reference/resources/runs.md) (15 domains, 85 operations)
- [AI Agent Tools](reference/tools.md)
- [Pagination](reference/pagination.md)
- [Streaming](reference/streaming.md)
- [Exceptions](reference/exceptions.md)
- [Types](reference/types/runs.md)
