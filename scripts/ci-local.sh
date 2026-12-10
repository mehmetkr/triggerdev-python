#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CI_YML="$REPO_ROOT/.github/workflows/ci.yml"

# ── Drift detection ──────────────────────────────────────────────────
# Extract every "uv run" command from CI, regardless of whether it appears
# on a single-line "- run:" step or inside a multi-line "run: |" block.
ci_commands=$(grep -oE 'uv run [^ ].*' "$CI_YML" | sort -u)

local_commands=$(sort -u <<'COMMANDS'
uv run mkdocs build --strict
uv run ruff check src/ tests/
uv run ruff format --check src/ tests/
uv run mypy src/
uv run pyright src/
uv run pytest -q
COMMANDS
)

if [[ "$ci_commands" != "$local_commands" ]]; then
    echo "ERROR: CI / local pipeline drift detected!"
    echo ""
    echo "In CI but not in this script:"
    comm -23 <(echo "$ci_commands") <(echo "$local_commands") | sed 's/^/  + /'
    echo ""
    echo "In this script but not in CI:"
    comm -13 <(echo "$ci_commands") <(echo "$local_commands") | sed 's/^/  - /'
    echo ""
    echo "Update scripts/ci-local.sh to match .github/workflows/ci.yml"
    exit 1
fi

echo "✓ Pipeline parity verified"
echo ""

# ── Sync (match CI's install step) ──────────────────────────────────
echo "=== sync ==="
uv sync --frozen --all-extras --all-groups 2>/dev/null || uv sync --all-extras --all-groups
echo ""

# ── Checks (same order as CI) ───────────────────────────────────────
echo "=== lint ==="
uv run ruff check src/ tests/
uv run ruff format --check src/ tests/
echo ""

echo "=== typecheck ==="
uv run mypy src/
uv run pyright src/
echo ""

echo "=== test ==="
uv run pytest -q
echo ""

echo "=== docs ==="
uv run mkdocs build --strict
echo ""

echo "All checks passed."
