#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown>=3.5"]
# ///
"""Render an API document's Markdown into its HTML twin, then verify the two match.

Usage:
    uv run md2html.py docs/THIRD_PARTY_APIS.md

Writes the .html beside the .md: the page template and its CSS, a table of contents built from the
h1-h3 headings, GitHub-style heading anchors (CJK kept, duplicates numbered -1, -2), and every table
wrapped so it scrolls on a narrow screen. Then it checks that the HTML carries the same text as the
Markdown and that every in-page link lands on an anchor; any failure exits 1.

Knows the template and how headings become anchors; knows nothing about what the document says,
so the API documentation rules stay in api-doc-style.md.
"""

import html
import re
import sys
from pathlib import Path
from string import Template

import markdown

PAGE = Template("""<!doctype html>
<html lang="$lang">

<head>
  <meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>$title</title>
  <style>
$css
  </style>
</head>
<body>
<div class="layout">
  <div class="toc" role="navigation" aria-label="$toc_label">
    <h2>$toc_label</h2>
$toc
  </div>
  <div class="content" role="main">
$body
  </div>
</div>
</body>

</html>
""")

CSS = """:root {
  --bg: #0f1216;
  --panel: #161b22;
  --panel-2: #11161d;
  --border: #2a313a;
  --fg: #e6edf3;
  --muted: #9aa4af;
  --accent: #58a6ff;
  --accent-2: #7ee787;
  --accent-3: #f0b429;
  --code-bg: #0b1016;
}

* {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--fg);
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang TC", "Noto Sans TC", sans-serif;
  line-height: 1.6;
}

a {
  color: var(--accent);
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}

.layout {
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr);
  min-height: 100vh;
}

.toc {
  position: sticky;
  top: 0;
  height: 100vh;
  overflow: auto;
  padding: 28px 22px;
  border-right: 1px solid var(--border);
  background: #0c1015;
}

.toc h2 {
  margin: 0 0 14px;
  font-size: 13px;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: .08em;
}

.toc a {
  display: block;
  padding: 6px 0;
  color: var(--fg);
  font-size: 13px;
}

.toc a.level-1 {
  margin-top: 8px;
  font-weight: 700;
}

.toc a.level-2 {
  padding-left: 10px;
  color: #c9d1d9;
}

.toc a.level-3 {
  padding-left: 22px;
  color: var(--muted);
}

.content {
  max-width: 1160px;
  padding: 36px 32px 84px;
}

h1 {
  margin: 0 0 10px;
  font-size: 32px;
  line-height: 1.2;
}

h2 {
  margin: 44px 0 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border);
  font-size: 26px;
}

h3 {
  margin: 34px 0 10px;
  color: var(--fg);
  font-size: 21px;
}

h4 {
  margin: 22px 0 8px;
  color: var(--accent-2);
  font-size: 15px;
}

p {
  margin: 10px 0 14px;
  color: #d6dde5;
}

.source-note {
  margin: 0 0 24px;
  color: var(--muted);
  font-size: 14px;
}

code,
pre {
  font-family: "SF Mono", Menlo, Consolas, monospace;
  font-size: 13px;
}

p code,
li code,
td code,
th code {
  padding: 1px 6px;
  border-radius: 4px;
  background: var(--code-bg);
  color: var(--accent-2);
  white-space: nowrap;
}

pre {
  margin: 12px 0 18px;
  padding: 14px;
  overflow-x: auto;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--code-bg);
}

pre code {
  color: #d6dde5;
  white-space: pre;
}

.table-wrap {
  overflow-x: auto;
  margin: 12px 0 20px;
}

table {
  width: 100%;
  min-width: 720px;
  border-collapse: collapse;
  font-size: 14px;
}

th,
td {
  padding: 9px 10px;
  border-bottom: 1px solid var(--border);
  text-align: left;
  vertical-align: top;
}

th {
  color: var(--accent-3);
  font-weight: 600;
}

ul {
  margin: 8px 0 18px;
  padding-left: 22px;
}

li {
  margin: 5px 0;
}

.content blockquote {
  margin: 12px 0 18px;
  padding: 8px 16px;
  border-left: 4px solid var(--border);
  border-radius: 0 6px 6px 0;
  background: var(--panel-2);
}

.content blockquote p {
  margin: 4px 0;
  color: var(--muted);
}

.endpoint {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin: 6px 0 16px;
  padding: 8px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--panel);
}

.method {
  display: inline-block;
  min-width: 64px;
  padding: 3px 10px;
  border-radius: 4px;
  color: #0b1016;
  font-family: "SF Mono", Menlo, Consolas, monospace;
  font-size: 13px;
  font-weight: 700;
  text-align: center;
}

.method-get { background: #61affe; }
.method-post { background: #49cc90; }
.method-put { background: #fca130; }
.method-patch { background: #50e3c2; }
.method-delete { background: #f93e3e; }

.endpoint .path {
  color: var(--fg);
  font-size: 14px;
  word-break: break-all;
}

@media (max-width: 860px) {
  .layout {
    display: block;
  }

  .toc {
    position: static;
    height: auto;
    border-right: 0;
    border-bottom: 1px solid var(--border);
  }

  .content {
    padding: 28px 18px 64px;
  }

  table {
    min-width: 620px;
  }
}"""

_CJK = re.compile(r"[\u4e00-\u9fff]")
# Markup that renders as nothing in HTML, dropped from both sides before the text comparison.
_SYNTAX = re.compile(r"[`*_#|>\\-]")


def _slug(text: str, seen: dict[str, int]) -> str:
    """A GitHub-style anchor: tags and punctuation dropped, spaces to hyphens, CJK kept, repeats numbered."""
    plain = html.unescape(re.sub(r"<[^>]+>", "", text)).lower()
    slug = re.sub(r"[^\w\- ]", "", plain).replace(" ", "-")
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else f"{slug}-{count}"


def render(markdown_text: str) -> str:
    """The whole HTML page for one Markdown document."""
    body = markdown.markdown(markdown_text, extensions=["tables", "fenced_code"])

    # Anchor each h1-h3 and list it in the table of contents, in document order.
    seen: dict[str, int] = {}
    toc: list[str] = []

    def anchor(match: re.Match[str]) -> str:
        level, inner = match.group(1), match.group(2)
        heading_id = _slug(inner, seen)
        toc.append(f'    <a class="level-{level}" href="#{heading_id}">{inner}</a>')
        return f'<h{level} id="{heading_id}">{inner}</h{level}>'

    body = re.sub(r"<h([1-3])>(.*?)</h\1>", anchor, body)
    # The method and path line under an endpoint heading becomes a Swagger-style bar: a badge
    # colored by method, then the path, so it stands apart from code spans in the prose.
    body = re.sub(
        r"(</h3>\n)<p><code>(GET|POST|PUT|PATCH|DELETE) ([^<]+)</code></p>",
        lambda match: (
            f'{match.group(1)}<div class="endpoint"><span class="method method-{match.group(2).lower()}">'
            f'{match.group(2)}</span><code class="path">{match.group(3)}</code></div>'
        ),
        body,
    )
    # A table cell holding only a method gets the same colored badge, so the overview table and
    # the endpoint bars read alike.
    body = re.sub(
        r"<td><code>(GET|POST|PUT|PATCH|DELETE)</code></td>",
        lambda match: (
            f'<td><span class="method method-{match.group(1).lower()}">{match.group(1)}</span></td>'
        ),
        body,
    )
    body = body.replace("<table>", '<div class="table-wrap">\n<table>').replace(
        "</table>", "</table>\n</div>"
    )

    # The page language follows the text, so an English document gets an English page.
    chinese = bool(_CJK.search(markdown_text))
    title = re.search(r"^# (.+)$", markdown_text, re.M)
    return PAGE.substitute(
        lang="zh-Hant" if chinese else "en",
        title=html.escape(title.group(1)) if title else "",
        css=CSS,
        toc_label="目錄" if chinese else "Contents",
        toc="\n".join(toc),
        body=body,
    )


def verify(markdown_text: str, page: str) -> list[str]:
    """What is wrong with the rendered page; empty when it matches the Markdown."""
    problems = []
    content = page.split('role="main">', 1)[1]

    # Same text: compare with markup, link targets and whitespace stripped from both sides.
    source = re.sub(r"```\w*", "", markdown_text)
    source = re.sub(r"^\s*\d+\.\s+", "", source, flags=re.M)  # Ordered-list markers render as <li>
    source = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", source)
    rendered = html.unescape(re.sub(r"<[^>]+>", "", content))
    source, rendered = (re.sub(r"\s+", "", _SYNTAX.sub("", text)) for text in (source, rendered))
    if source != rendered:
        at = next(
            (i for i, (a, b) in enumerate(zip(source, rendered, strict=False)) if a != b),
            min(len(source), len(rendered)),
        )
        problems.append(
            f"text differs near: Markdown {source[at - 30 : at + 30]!r} / HTML {rendered[at - 30 : at + 30]!r}"
        )

    # Every in-page link lands on an anchor.
    anchors = set(re.findall(r'id="([^"]+)"', page))
    problems.extend(
        f"broken link #{target}"
        for target in sorted(set(re.findall(r'href="#([^"]+)"', page)))
        if target not in anchors
    )
    return problems


def main(argv: list[str]) -> int:
    """Render the .md named on the command line to the .html beside it and verify the result."""
    if len(argv) != 1 or not argv[0].endswith(".md"):
        print("usage: md2html.py DOCUMENT.md", file=sys.stderr)
        return 2
    source_path = Path(argv[0])
    markdown_text = source_path.read_text()

    page = render(markdown_text)
    target = source_path.with_suffix(".html")
    target.write_text(page)

    problems = verify(markdown_text, page)
    for problem in problems:
        print(f"{target}: {problem}", file=sys.stderr)
    if not problems:
        print(f"{target}: rendered and verified")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
