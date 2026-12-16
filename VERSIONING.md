# Versioning

## Semantic versioning

This project follows [Semantic Versioning 2.0.0](https://semver.org/):

- **Patch** (0.3.x): bug fixes and documentation updates. No API changes.
- **Minor** (0.x.0): new features, new resource clients, new types. Existing
  public API remains backwards compatible.
- **Major** (x.0.0): breaking changes to the public API. See [MIGRATION.md](MIGRATION.md)
  for upgrade instructions.

Pre-1.0 releases (0.x.y) may include breaking changes in minor versions. Each
breaking change is documented in the [changelog](CHANGELOG.md) and
[migration guide](MIGRATION.md).

## Public API

The public API consists of:

- `Client` and `AsyncClient` classes and their constructor arguments
- All resource client methods (e.g., `client.runs.list()`)
- All Pydantic model classes in `triggerdev.types`
- All exception classes in `triggerdev`
- `ChannelClient` and `AsyncChannelClient` for SSE streaming
- Protocol classes (`SyncTriggerDevClient`, `AsyncTriggerDevClient`)
- AI agent tool definitions (`triggerdev.tools`)

Internal modules prefixed with `_` (e.g., `_base_client`, `_retry`) are not
part of the public API and may change without notice.

## Supported Python versions

| Python | Status |
|--------|--------|
| 3.14   | Supported (CI tested) |
| 3.13   | Supported (CI tested) |
| 3.12   | Supported (CI tested) |
| 3.11   | Supported (CI tested, minimum) |
| 3.10   | Not supported |

The minimum supported version is declared in `pyproject.toml` under
`requires-python`. When a Python version reaches
[end of life](https://devguide.python.org/versions/), support is dropped in the
next minor release with at least 3 months' notice.

New Python versions are added to the CI matrix within 3 months of their stable
release.

## Deprecation policy

Before removing or changing a public API:

1. The existing API continues to work for at least one minor release.
2. A deprecation warning is emitted using `warnings.warn()` with
   `DeprecationWarning`.
3. The deprecation is documented in the changelog.
4. The API is removed in the next major release (or next minor release pre-1.0).
