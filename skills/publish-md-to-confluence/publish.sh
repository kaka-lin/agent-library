#!/usr/bin/env bash
# Publish a Markdown file to Confluence, optionally under a parent page.
#
# Usage:
#   ./publish.sh <file.md> [parent] [-s SPACE] [-t "Title"] [--dry-run]
#
#   file.md   path to the Markdown file
#   parent    a Confluence page URL, a bare page id, or a parent page title.
#             Omit to publish at the top level of the space.
#
# Examples:
#   ./publish.sh docs/design.md
#   ./publish.sh docs/design.md https://<site>.atlassian.net/wiki/spaces/<SPACE>/pages/<page-id>/<Title>
#   ./publish.sh docs/design.md <page-id> --dry-run
#
# The page title comes from the file's `title:` front matter, falling back to its
# top-level heading. Override with `-t "Some Title"`.
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -lt 1 ]]; then
  sed -n '2,17p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//' >&2
  exit 1
fi

if [[ ! -f "$SKILL_DIR/.env" ]]; then
  echo "Missing $SKILL_DIR/.env — copy .env.example and fill it in." >&2
  exit 1
fi

set -a
# shellcheck source=/dev/null
source "$SKILL_DIR/.env"
set +a

# A bare `--` was the old separator before md2cf flags; drop it so old commands still work.
ARGS=()
for arg in "$@"; do [[ "$arg" == "--" ]] || ARGS+=("$arg"); done

uv run --no-project --with md2cf --with pillow python "$SKILL_DIR/publish.py" "${ARGS[@]}"
