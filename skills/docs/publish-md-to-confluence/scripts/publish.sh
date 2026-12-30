#!/usr/bin/env bash
# Run publish.py with the credentials in .env; see `publish.sh --help`.
set -euo pipefail

skill="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec uv run --env-file "$skill/.env" "$skill/scripts/publish.py" "$@"
