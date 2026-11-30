# Changelog

All notable changes to this project will be documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/).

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

[0.1.0]: https://github.com/mehmetkr/triggerdev-python/releases/tag/v0.1.0
