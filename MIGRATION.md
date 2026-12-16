# Migration Guide

This guide documents breaking changes between versions and how to update your
code.

## 0.3.0 to 1.0.0

No breaking changes. This release marks the public API as stable:

- 6 new resource domains (concurrency limits, dashboards, deployments, environment variables, queues, query) bringing total coverage to 85 operations across 15 domains
- Per-request timeout override on all methods
- SSE auto-reconnect via `read_with_reconnect()`
- Protocol classes and `SendResult` TypedDict for structural typing
- `ChannelClient` and `AsyncChannelClient` are now importable directly from `triggerdev`

If you were importing `ChannelClient` from the private `triggerdev._channels`
module, update to the public import:

```python
# Before
from triggerdev._channels import ChannelClient

# After
from triggerdev import ChannelClient
```

## 0.2.0 to 0.3.0

No breaking changes. New features only:

- AI agent tool definitions module (`triggerdev.tools`)
- `langchain-core` optional dependency (`pip install triggerdev[langchain]`)

## 0.1.0 to 0.2.0

### AsyncClient added

The `AsyncClient` class was introduced as the async counterpart to `Client`.
No changes are required for existing sync code.

### Retry behavior

Automatic retries were added for transient errors (408, 429, 5xx). POST and
PATCH requests are never retried to prevent duplicate resource creation.

If you relied on the SDK raising immediately on transient errors, set
`max_retries=0`:

```python
client = Client(api_key="...", max_retries=0)
```

### Streaming

SSE streaming was added via `ChannelClient` and `AsyncChannelClient`. This is
a new feature; no existing code is affected.

## Pre-0.1.0 to 0.1.0

Initial release. No prior version to migrate from.
