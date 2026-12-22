# Changelog

All notable changes to this project will be documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.2.0] - 2026-12-22

### Added

- Flat keyword arguments for request body methods: `waitpoints.create_token()`, `waitpoints.complete_token()`, `sessions.create()`, `sessions.update()`, `sessions.close()`, and `webhooks.create_waiter()` now accept flat kwargs as an alternative to constructing a Pydantic model. The original `body=` parameter continues to work. Passing both raises `ValueError`.
- `runs.poll()` convenience method (sync and async) that polls a run until it reaches a terminal status, with configurable `interval` and `poll_timeout` parameters.
- `PollingTimeoutError` exception raised when `runs.poll()` exceeds its time budget, with structured `run_id`, `status`, and `elapsed` attributes.
- `TERMINAL_STATUSES` frozenset in `triggerdev.resources.runs` for programmatic access to all terminal run statuses.

## [1.1.0] - 2026-12-19

### Added

- `TRIGGER_API_URL` environment variable for configuring the API base URL, matching the official Trigger.dev ecosystem convention. `TRIGGER_DEV_BASE_URL` continues to work as a fallback.
- Rate limit responses (429) are now retried for all HTTP methods, including POST and PATCH, since 429 indicates the server rejected the request before execution.

### Changed

- README: added self-hosted configuration section, updated retry behavior documentation.

## [1.0.1] - 2026-12-18

### Fixed

- README: clarified that automatic retries apply only to idempotent requests, not POST or PATCH
- README: added `auto_paging_iter()` example to the "List and filter runs" section

### Changed

- PyPI classifier bumped from "Development Status :: 3 - Alpha" to "Development Status :: 4 - Beta"

## [1.0.0] - 2026-12-16

### Added

- Tier 3 Pydantic v2 models across 6 domains: queues (8 types), concurrency limits (12 types), deployments (9 types), environment variables (5 types), query execution (9 types, first discriminated union), dashboards (20 types, 4-variant display discriminated union)
- **Queues** resource client: list, retrieve, pause, override_concurrency, reset_concurrency
- **Concurrency Limits** resource client: list, retrieve, override, pause, reset
- **Deployments** resource client: list, retrieve, latest, promote
- **Environment Variables** resource client: list, create, upload, retrieve, delete, update
- **Query** resource client: execute, schema
- **Dashboards** resource client: list, create, retrieve, update, replace, delete, add_widget, update_widget, delete_widget
- Per-request timeout override on all 170 public methods via `timeout` parameter
- `Timeout` class re-exported from the package for granular connect/read/write/pool configuration
- `read_with_reconnect()` on `ChannelClient` and `AsyncChannelClient` for automatic SSE reconnection with exponential backoff and `Last-Event-ID` resume
- `SyncTriggerDevClient` and `AsyncTriggerDevClient` runtime-checkable Protocol classes for structural typing
- `SendResult` TypedDict for typed channel send responses
- `ChannelClient` and `AsyncChannelClient` re-exported from the package (previously required private `_channels` import)
- 35 `assert_type` tests verified by pyright in CI
- Full contributing guide with contributor workflow (`CONTRIBUTING.md`)
- `CODE_OF_CONDUCT.md` (Contributor Covenant v2.1)
- Refined pull request and issue templates
- `VERSIONING.md` with semver policy, Python version support matrix, and deprecation policy
- `MIGRATION.md` with version migration guide
- 7 runnable example scripts: basic usage, async usage, pagination, error handling, streaming, timeout configuration, AI agent tools
- API reference pages for all 15 resource domains and 16 type modules (37 pages total)

### Changed

- API coverage expanded from 54 to 85 operations across 15 resource domains (full Trigger.dev management API coverage)
- Documentation site expanded from 25 to 37 pages

## [0.3.0] - 2026-12-11

### Added

- AI agent tool definitions module (`triggerdev.tools`) with 10 curated tools covering task management, run inspection, scheduling, and error handling
- `ToolDefinition` dataclass and `get_tool_definitions()` registry for framework-agnostic tool metadata
- `create_tool_executor(client)` factory that binds tool definitions to a live SDK client
- OpenAI, Anthropic, and LangChain adapter functions (`to_openai_tools`, `to_anthropic_tools`, `to_langchain_tools`)
- `langchain-core` optional dependency extra (`pip install triggerdev[langchain]`)
- API reference documentation page for the tools module
- ADR-005: AI agent tool integration design

### Changed

- `langchain-core` optional dependency bound tightened to `>=1.3.0,<2.0`
- `httpx2` bumped to 2.18.1
- `httpcore2` bumped to 2.18.1
- `uv sync` step added to `ci-local.sh` to match CI environment before running checks
- GitHub Actions `upload-pages-artifact` bumped to v5, `deploy-pages` bumped to v5

## [0.2.0] - 2026-12-09

### Added

- `AsyncClient` with identical API surface to sync `Client` (22 async methods across 3 resource namespaces)
- Retry with exponential backoff for transient errors (408, 429, 5xx) with `retry-after`/`retry-after-ms` header support, configurable `max_retries` (default 2)
- Method-aware retry policy: POST and PATCH are never retried (RFC 9110 Section 9.2.2 idempotency), preventing duplicate resource creation on transient failures
- SSE streaming client for session channels (`ChannelClient`, `AsyncChannelClient`) with W3C-compliant inline parser, `Last-Event-ID` reconnection, and typed `Stream[T]`/`AsyncStream[T]` wrappers
- 3 streaming exception classes: `StreamingError`, `SessionClosedError`, `SessionExpiredError`
- Tier 2 Pydantic v2 models across 6 domains: sessions (8 types), batches (6 types), waitpoints (8 types), webhooks (26 types), bulk actions (14 types), errors (7 types), plus 2 shared types
- **Sessions** resource client: create, list, retrieve, update, close
- **Batches** resource client: retrieve, results
- **Waitpoints** resource client: create_token, list_tokens, complete_token_callback (unauthenticated), complete_token, retrieve_token
- **Webhooks** resource client: list/retrieve/enable/disable endpoints, rotate/set secrets, create/cancel waiters, list/retrieve/replay deliveries
- **Bulk Actions** resource client: list, create (discriminated union body), retrieve, abort
- **Errors** resource client: list, retrieve, resolve, ignore, unresolve
- Percent-encoding of all URL path parameters per RFC 3986 (80 call sites across 9 resource files)
- Typed pagination iterators: `SyncCursorPage`/`AsyncCursorPage`, `SyncOffsetPage`/`AsyncOffsetPage` with `auto_paging_iter` and `iter_pages` for all 8 list endpoints
- Google-style docstrings on all 146 public methods
- API reference documentation site (mkdocs-material + mkdocstrings, 24 pages, GitHub Pages deployment)
- GitHub Actions SHA-pinned for supply chain security
- `auth_required` parameter on `_request` for unauthenticated endpoint support (waitpoint callbacks)
- `scripts/ci-local.sh` for local CI parity with drift detection
- ADR-002: Sync/async strategy
- ADR-004: Streaming/SSE client design
- Property-based tests (hypothesis) for serialization/deserialization roundtrips
- Integration tests against free tier sandbox (9 tests across 5 resources)

## [0.1.0] - 2026-11-30

Initial release of the Trigger.dev Python SDK.

### Added

- Sync `Client` with 22 endpoint methods across 3 resource namespaces
- **Tasks**: trigger, batch trigger (single-task and multi-task)
- **Runs**: list, retrieve, result, replay, cancel, reschedule, update metadata, add tags, events, trace
- **Schedules**: list, create, retrieve, update, delete, activate, deactivate, timezones
- 39 Pydantic v2 models generated from the Trigger.dev OpenAPI spec (Tier 1)
- 16 typed exception classes covering all HTTP status codes with structured error responses
- `httpx2`-based HTTP client with configurable timeouts and base URL
- Trusted Publishing (OIDC) to PyPI via GitHub Actions
- Full type coverage: `pyright strict` and `mypy strict` with zero errors
- 101 unit tests across client, exceptions, and all resource endpoints
- `py.typed` marker for PEP 561 compliance

[Unreleased]: https://github.com/mehmetkr/triggerdev-python/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/mehmetkr/triggerdev-python/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/mehmetkr/triggerdev-python/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/mehmetkr/triggerdev-python/compare/v0.3.0...v1.0.0
[0.3.0]: https://github.com/mehmetkr/triggerdev-python/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/mehmetkr/triggerdev-python/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/mehmetkr/triggerdev-python/releases/tag/v0.1.0
