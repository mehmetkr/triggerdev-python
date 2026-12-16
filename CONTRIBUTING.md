# Contributing to triggerdev-python

Thanks for your interest in contributing. This guide walks you through the full
development workflow.

For security vulnerabilities, see [SECURITY.md](SECURITY.md). This project
follows the [Contributor Covenant](CODE_OF_CONDUCT.md) code of conduct.

## Reporting issues

Use the [issue templates](https://github.com/mehmetkr/triggerdev-python/issues/new/choose)
to file bug reports or feature requests. Please search existing issues first to
avoid duplicates.

## Prerequisites

- Python 3.11 or later
- [uv](https://docs.astral.sh/uv/) for dependency management and virtual environments

## Development setup

```bash
# Fork on GitHub, then clone your fork
git clone https://github.com/<your-username>/triggerdev-python.git
cd triggerdev-python

# Install all dependencies (including dev, docs, and optional extras)
uv sync --frozen --all-extras --all-groups

# Verify everything works
./scripts/ci-local.sh
```

To install the package in editable mode from source:

```bash
uv pip install -e ".[langchain]"
```

## Project structure

```
src/triggerdev/
    __init__.py          # Public API and exports
    _client.py           # Sync client (Client)
    _async_client.py     # Async client (AsyncClient)
    _base_client.py      # Shared HTTP client infrastructure
    _channels.py         # SSE streaming (ChannelClient, AsyncChannelClient)
    _streaming.py        # Stream/AsyncStream wrappers and SSE parser
    _protocols.py        # Protocol type contracts
    _models.py           # Pydantic model base class
    _exceptions.py       # Exception hierarchy
    _pagination.py       # Cursor-based pagination
    _retry.py            # Retry logic with exponential backoff
    _timeout.py          # Timeout configuration
    _url.py              # URL encoding utilities
    _version.py          # Version string
    types/               # Pydantic v2 models (generated from OpenAPI spec)
    resources/           # Resource clients (one per API domain)
    tools/               # AI agent tool definitions (LangChain-compatible)
tests/
    test_*.py            # Mirrors src/ structure
scripts/
    ci-local.sh          # Runs the full CI pipeline locally
```

### Generated code

The Pydantic models in `src/triggerdev/types/` are generated from the
Trigger.dev OpenAPI specification. Do not edit these files by hand. If a model
is incorrect, file an issue describing the discrepancy with the API response.

## Running checks

The single entry point for all CI checks is:

```bash
./scripts/ci-local.sh
```

This script verifies parity with the GitHub Actions CI pipeline and runs every
check in the same order: lint, format, typecheck (mypy + pyright), test, and
docs build. Always run it before opening a PR.

You can also run checks individually:

### Linting and formatting

```bash
uv run ruff check src/ tests/           # lint
uv run ruff format --check src/ tests/  # format check
```

To auto-fix issues:

```bash
uv run ruff check --fix src/ tests/
uv run ruff format src/ tests/
```

### Type checking

The project enforces both pyright strict and mypy strict with zero errors:

```bash
uv run mypy src/
uv run pyright src/
```

### Tests

```bash
uv run pytest -q                            # full suite
uv run pytest tests/test_channels.py -q     # single file
uv run pytest -k "test_reconnect" -q        # by name pattern
```

The test suite uses [pytest](https://docs.pytest.org/) with
[hypothesis](https://hypothesis.readthedocs.io/) for property-based testing and
[respx](https://lundberg.github.io/respx/) for HTTP mocking. Coverage is
enforced at 90% (currently above 94%).

CI runs the test matrix across Python 3.11, 3.12, 3.13, and 3.14.

### Documentation

```bash
uv run mkdocs build --strict
```

## Code style

- **Type annotations** on all public and private functions and variables.
  pyright strict and mypy strict must pass with zero errors.
- **Ruff** handles linting (26 rule sets enabled) and formatting. No additional
  configuration needed.
- **No `dict[str, Any]`** in type signatures. Use `JsonValue`, `TypedDict`, or
  specific Pydantic models.
- **`from __future__ import annotations`** at the top of every module.
- **American English** in all documentation and comments.

## Writing tests

Every change must include tests. Follow these conventions:

- One test file per source file, mirroring the `src/` structure.
- Use `respx` for mocking HTTP responses, with `assert_all_called=True`.
- Use `hypothesis` for property-based tests on Pydantic models (the `ci`
  profile runs 200 examples; `dev` runs 10).
- Async tests use `pytest.mark.asyncio`.
- Type-level tests use `assert_type()` from `typing` (checked by pyright in CI,
  no-op at runtime).

## Pull requests

1. Fork the repository and create a branch from `main`.
2. Make your changes, ensuring `./scripts/ci-local.sh` passes.
3. Write or update tests for your changes.
4. Use [Conventional Commits](https://www.conventionalcommits.org/) for commit
   messages (e.g., `feat: add batch cancel`, `fix: handle empty response`).
5. Open a pull request using the provided template.

Pull requests require all CI checks to pass before merging.

### What makes a good PR

- **Focused**: one concern per PR. A bug fix and a refactor are two PRs.
- **Tested**: new behavior has tests; changed behavior updates existing tests.
- **Typed**: no new `Any` types. Use the strictest type that fits.

## License

By contributing, you agree that your contributions will be licensed under the
[MIT License](LICENSE).
