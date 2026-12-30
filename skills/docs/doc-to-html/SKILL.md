---
name: doc-to-html
description: Render a repository document's Markdown (API_REFERENCE.md, THIRD_PARTY_APIS.md, ARCHITECTURE.md, a technical report, a proposal) into its HTML twin and verify the two match. Use after editing the .md of a document that keeps a .html beside it, or when asked to create or regenerate that HTML.
---

# Document HTML

The HTML twin of a repository document is generated from its Markdown, never edited by hand. This
skill does both halves of what the document's writing rule asks of the twin: render it, then
verify it carries the same text. How to write the Markdown itself is the rule's job, not this
skill's: `api-doc-style.md` for API documents, `architecture-doc-style.md` for `ARCHITECTURE.md`.

## Run

```bash
uv run <this-skill-dir>/scripts/md2html.py docs/THIRD_PARTY_APIS.md
uv run <this-skill-dir>/scripts/md2html.py --style report docs/features/order-export.md
```

- **Writes the `.html` beside the `.md`**, replacing any existing one. The template and CSS are
  inlined, so every repository's documents look the same. Images are not: whoever receives the page
  needs its `images/` folder too.
- **`--style` picks the look**:

  | Style | Look | For |
  | --- | --- | --- |
  | `api` (default) | light or dark with the reader's system, sidebar contents | `API_REFERENCE.md`, `THIRD_PARTY_APIS.md`, `ARCHITECTURE.md` |
  | `report` | always light, narrow column, larger type, undecided items as callouts, prints cleanly | technical reports and proposals |

- **Needs only `uv`**, which installs the script's one dependency on the fly.

## What It Produces

- A sidebar table of contents from the h1–h3 headings.
- Blocks parsed as GitHub parses them (CommonMark plus tables), so what looks right there looks
  right here.
- GitHub-style heading anchors, so the `.md`'s `[text](#anchor)` links work unchanged in the HTML:
  punctuation dropped, spaces to hyphens, CJK kept, a repeated heading numbered `-1`, `-2`. A link
  that hyphenates a path, `#get-api-users` for `GET /api/users`, still reaches its heading.
- GitHub alerts such as `> [!NOTE]` as callouts.
- HTTP method badges on an endpoint line under an h3, and on a method alone in a table cell.
- Every table wrapped to scroll sideways on a narrow screen.
- `lang="zh-Hant"` and a `目錄` label when the document contains Chinese, `en` and `Contents`
  otherwise.
- Each ` ```mermaid ` block drawn as a diagram in the browser. The page loads mermaid.js from a
  CDN only when it has a diagram; offline, the diagram's source shows instead.
- What the `.md` keeps for its published page dropped: a `[[_TOC_]]` line and Confluence macros
  (`<ac:structured-macro>`).
- Markdown inside `<details>` rendered, so a step can open to its details. It needs a blank line
  after `<summary>` and before `</details>`, as on GitHub.

## Changing the Skill

A new style is a new `assets/styles/<name>.css`, overriding the variables or layout of `base.css`,
plus its Mermaid theme in `MERMAID_THEMES`.

After changing `md2html.py`, run the tests as the first lines of `scripts/test_md2html.py` say.

## Verification

After writing, the script checks three things and exits 1 with the problem on stderr if any
fails:

- **Same text**: markup, link targets and whitespace stripped from both files, then compared.
  A difference means the Markdown used syntax the renderer does not support.
- **No table left as text**, as happens when its header separator is missing.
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
