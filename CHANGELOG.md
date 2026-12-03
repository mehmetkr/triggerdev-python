# Changelog

All notable changes to this project will be documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `AsyncClient` with identical API surface to sync `Client` (22 async methods across 3 resource namespaces)
- Retry with exponential backoff for transient errors (408, 429, 5xx) with `retry-after`/`retry-after-ms` header support, configurable `max_retries` (default 2)
- SSE streaming client for session channels (`ChannelClient`, `AsyncChannelClient`) with W3C-compliant inline parser, `Last-Event-ID` reconnection, and typed `Stream[T]`/`AsyncStream[T]` wrappers
- 3 streaming exception classes: `StreamingError`, `SessionClosedError`, `SessionExpiredError`
- Tier 2 Pydantic v2 models across 6 domains: sessions (8 types), batches (6 types), waitpoints (8 types), webhooks (26 types), bulk actions (14 types), errors (7 types), plus 2 shared types
- **Sessions** resource client: create, list, retrieve, update, close
- **Batches** resource client: retrieve, results
- **Waitpoints** resource client: create_token, list_tokens, complete_token_callback (unauthenticated), complete_token, retrieve_token
- **Webhooks** resource client: list/retrieve/enable/disable endpoints, rotate/set secrets, create/cancel waiters, list/retrieve/replay deliveries
- **Bulk Actions** resource client: list, create (discriminated union body), retrieve, abort
- **Errors** resource client: list, retrieve, resolve, ignore, unresolve
- `auth_required` parameter on `_request` for unauthenticated endpoint support (waitpoint callbacks)
- `scripts/ci-local.sh` for local CI parity with drift detection
- ADR-004: Streaming/SSE client design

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

[Unreleased]: https://github.com/mehmetkr/triggerdev-python/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/mehmetkr/triggerdev-python/releases/tag/v0.1.0
