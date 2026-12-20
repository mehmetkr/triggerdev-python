# triggerdev

[![PyPI](https://img.shields.io/pypi/v/triggerdev)](https://pypi.org/project/triggerdev/)
[![CI](https://github.com/mehmetkr/triggerdev-python/actions/workflows/ci.yml/badge.svg)](https://github.com/mehmetkr/triggerdev-python/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](https://github.com/mehmetkr/triggerdev-python/blob/main/LICENSE)

The first fully typed Python SDK for the [Trigger.dev](https://trigger.dev) management API. Built with Pydantic v2 models generated from the OpenAPI spec, covering 85 operations across 15 resource domains with both sync and async clients. Includes AI agent tool definitions with adapters for OpenAI, Anthropic, and LangChain.

## Installation

Requires Python 3.11 or later.

```sh
uv add triggerdev
```

Or with pip:

```sh
pip install triggerdev
```

## Getting started

Set your Trigger.dev secret key as an environment variable:

```sh
export TRIGGER_SECRET_KEY="tr_dev_sk_..."
```

Then trigger your first task:

```python
from triggerdev import Client

with Client() as client:
    result = client.tasks.trigger("my-task", payload={"user_id": 42})
    print(result.id)
```

You can also pass the API key explicitly:

```python
client = Client(api_key="tr_dev_sk_...")
```

### Self-hosted instances

Point the SDK at your own Trigger.dev API with the `TRIGGER_API_URL` environment variable:

```sh
export TRIGGER_API_URL="https://trigger.your-company.com"
```

Or pass it directly:

```python
client = Client(base_url="https://trigger.your-company.com")
```

The resolution order is: `base_url` parameter > `TRIGGER_API_URL` env var > `TRIGGER_DEV_BASE_URL` env var > `https://api.trigger.dev`.

## Async support

Every method is available on both the sync `Client` and the `AsyncClient`:

```python
import asyncio
from triggerdev import AsyncClient

async def main():
    async with AsyncClient() as client:
        result = await client.tasks.trigger("my-task", payload={"user_id": 42})
        print(result.id)

asyncio.run(main())
```

## Features

### Trigger tasks

```python
from triggerdev import Client

with Client() as client:
    # Trigger a single task
    result = client.tasks.trigger("send-welcome-email", payload={"user_id": 42})

    # Batch trigger the same task with multiple payloads
    result = client.tasks.batch_trigger("send-welcome-email", items=[
        {"payload": {"user_id": 1}},
        {"payload": {"user_id": 2}},
    ])
```

### List and filter runs

```python
from triggerdev import Client

with Client() as client:
    # List runs with status filter
    runs = client.runs.list(status=["QUEUED", "EXECUTING"])
    for run in runs.data:
        print(f"{run.id}: {run.status}")

    # Auto-paginate through all results
    for run in client.runs.list(status=["COMPLETED"]).auto_paging_iter():
        print(f"{run.id}: {run.status}")

    # Retrieve a specific run
    run = client.runs.retrieve("run_1234")
    print(run.task_identifier)

    # Poll a run until it completes
    finished = client.runs.poll("run_1234", interval=2.0, poll_timeout=60.0)
    print(f"Run finished with status: {finished.status}")
```

### Manage schedules

```python
from triggerdev import Client

with Client() as client:
    schedule = client.schedules.create(
        task="daily-report",
        cron="0 9 * * *",
        deduplication_key="daily-report-prod",
        timezone="America/New_York",
    )
    print(schedule.id)
```

### Sessions

```python
from triggerdev import Client
from triggerdev.types.sessions import SessionTriggerConfig

with Client() as client:
    # Create a session with flat kwargs
    session = client.sessions.create(
        type="SEQUENCE",
        task_identifier="my-task",
        trigger_config=SessionTriggerConfig(base_payload={"key": "value"}),
    )
    print(session.run_id)

    # List sessions with filters
    result = client.sessions.list(status=["RUNNING"], page_size=10)
    for s in result.data:
        print(f"{s.id}: {s.type}")
```

### Webhooks

```python
from triggerdev import Client

with Client() as client:
    # List webhook endpoints
    endpoints = client.webhooks.list_endpoints()
    for ep in endpoints.data:
        print(f"{ep.id}: {ep.status}")

    # List deliveries with status filter
    deliveries = client.webhooks.list_deliveries(status=["FAILED"])
    for d in deliveries.data:
        print(f"{d.id}: {d.status}")

    # Replay a failed delivery
    client.webhooks.replay_delivery(delivery_id="del_123")
```

### Errors

```python
from triggerdev import Client

with Client() as client:
    # List errors for a task
    result = client.errors.list(task_identifier=["my-task"])
    for error in result.data:
        print(f"{error.fingerprint}: {error.error_message} ({error.count}x)")

    # Resolve an error
    client.errors.resolve(error_id="err_123")
```

### Bulk actions

```python
from triggerdev import Client
from triggerdev.types.bulk_actions import BulkActionFilter, CancelByFilterBody

with Client() as client:
    # Cancel runs matching a filter
    action = client.bulk_actions.create(
        body=CancelByFilterBody(
            action="cancel",
            filter=BulkActionFilter(
                task_identifier="my-task",
                status="QUEUED",
            ),
        ),
    )
    print(f"Bulk action created: {action.id}")
```

### AI agent tools

Expose SDK operations as tool definitions for AI agents. The `tools` module provides a registry of 10 curated tools with adapters for popular frameworks:

```python
from triggerdev import Client
from triggerdev.tools import get_tool_definitions, create_tool_executor

# Inspect available tools
for tool in get_tool_definitions():
    print(f"{tool.name}: {tool.description}")

# Bind tools to a live client
with Client() as client:
    executors = create_tool_executor(client)
    result = executors["list_runs"]({"status": ["EXECUTING"], "page_size": 5})
    print(result)
```

Framework adapters convert tool definitions to native formats:

```python
from triggerdev.tools import get_tool_definitions, create_tool_executor

definitions = get_tool_definitions()

# OpenAI function calling
from triggerdev.tools.openai import to_openai_tools
tools = to_openai_tools(definitions)

# Anthropic tool use
from triggerdev.tools.anthropic import to_anthropic_tools
tools = to_anthropic_tools(definitions)

# LangChain (requires `pip install triggerdev[langchain]`)
from triggerdev.tools.langchain import to_langchain_tools
with Client() as client:
    executors = create_tool_executor(client)
    tools = to_langchain_tools(definitions, executors)
```

### Error handling

Every API error maps to a typed exception with automatic retries on transient failures:

```python
from triggerdev import Client, AuthenticationError, NotFoundError, RateLimitError

with Client() as client:
    try:
        run = client.runs.retrieve("run_nonexistent")
    except NotFoundError as e:
        print(f"Not found: {e}")
    except AuthenticationError:
        print("Invalid API key")
    except RateLimitError:
        print("Rate limited, retry later")
```

Retries are automatic for transient errors with exponential backoff and jitter. Rate limit responses (429) are retried for all HTTP methods since the server rejects the request before execution. Other transient errors (408, 5xx) are retried only for idempotent methods (GET, PUT, DELETE, HEAD, OPTIONS). POST and PATCH requests are not retried on timeouts, connection errors, or server errors. Configure with `max_retries`:

```python
client = Client(max_retries=5)  # default is 2
```

## API coverage

| Resource | Operations | Methods |
|---|---|---|
| Tasks | 3 | trigger, batch_trigger, batch_trigger_multi |
| Runs | 12 | list, retrieve, result, replay, cancel, reschedule, update_metadata, add_tags, events, trace, trace_paged, poll |
| Schedules | 8 | list, create, retrieve, update, delete, activate, deactivate, timezones |
| Sessions | 5 | create, list, retrieve, update, close |
| Batches | 2 | retrieve, results |
| Waitpoints | 5 | create_token, list_tokens, complete_token_callback, complete_token, retrieve_token |
| Webhooks | 11 | list/retrieve/enable/disable endpoints, rotate/set secrets, create/cancel waiters, list/retrieve/replay deliveries |
| Bulk Actions | 4 | list, create, retrieve, abort |
| Errors | 5 | list, retrieve, resolve, ignore, unresolve |
| Concurrency Limits | 5 | list, retrieve, override, pause, reset |
| Dashboards | 9 | list, create, retrieve, update, replace, delete, add_widget, update_widget, delete_widget |
| Deployments | 4 | list, retrieve, latest, promote |
| Environment Variables | 6 | list, create, upload, retrieve, delete, update |
| Queues | 5 | list, retrieve, pause, override_concurrency, reset_concurrency |
| Query | 2 | execute, schema |

**Total: 85 operations** across 15 resource domains (full coverage of the Trigger.dev management API).

## Requirements

- Python 3.11+
- [httpx2](https://github.com/pydantic/httpx2) (installed automatically)
- [pydantic](https://docs.pydantic.dev/) v2 (installed automatically)
- [langchain-core](https://python.langchain.com/) (optional, for LangChain adapter: `pip install triggerdev[langchain]`)

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](https://github.com/mehmetkr/triggerdev-python/blob/main/CONTRIBUTING.md) for guidelines.

## License

[MIT](https://github.com/mehmetkr/triggerdev-python/blob/main/LICENSE)
