---
name: api-doc-html
description: Render an API document's Markdown (API_REFERENCE.md, THIRD_PARTY_APIS.md) into its HTML twin and verify the two match. Use after editing the .md of an API document that keeps a .html beside it, or when asked to create or regenerate that HTML.
---

# API Document HTML

The HTML twin of an API document is generated from its Markdown, never edited by hand. This skill
does both halves of what `api-doc-style.md` asks of the twin: render it, then verify it carries the
same text. How to write the Markdown itself is that rule's job, not this skill's.

## Run

```bash
uv run <this-skill-dir>/md2html.py docs/THIRD_PARTY_APIS.md
```

- **Writes the `.html` beside the `.md`**, replacing any existing one. The template and CSS are
  built in, so every repository's API documents look the same and a first run needs no HTML to
  start from.
- **Needs only `uv`.** The script declares its one dependency (`markdown`) inline, and `uv run`
  installs it on the fly.
- **Run it after every edit to the `.md`**, in the same change, so the pair never drifts.

## What It Produces

- A sidebar table of contents from the h1–h3 headings.
- GitHub-style heading anchors, so the `.md`'s `[text](#anchor)` links work unchanged in the HTML:
  punctuation dropped, spaces to hyphens, CJK kept, a repeated heading numbered `-1`, `-2`.
- Every table wrapped to scroll sideways on a narrow screen.
- `lang="zh-Hant"` and a `目錄` label when the document contains Chinese, `en` and `Contents`
  otherwise.

## Verification

After writing, the script checks two things and exits 1 with the problem on stderr if either
fails:

- **Same text**: markup, link targets and whitespace stripped from both files, then compared.
  A difference means the Markdown used syntax the renderer does not support, such as a table
  without its header separator.
- **No broken in-page links**: every `href="#…"` lands on an `id`.

A clean run prints `<file>.html: rendered and verified`. Report that line as the evidence.

## When the Anchors Change

Renaming a heading changes its anchor. Before and after a rename, compare the anchor sets so links
from other files (a README pointing at `THIRD_PARTY_APIS.md#threads`) are caught:

```bash
grep -o 'id="[^"]*"' docs/THIRD_PARTY_APIS.html | sort > /tmp/anchors-before
# edit the .md, run md2html.py
grep -o 'id="[^"]*"' docs/THIRD_PARTY_APIS.html | sort | diff /tmp/anchors-before -
```
