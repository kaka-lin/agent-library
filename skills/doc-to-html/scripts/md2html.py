# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown-it-py"]
# ///
"""Render a Markdown document to the .html beside it, then check that the two match.

The page inlines its template and style; the document's images stay separate files.
This module knows Markdown and the page layout, not what a document should say.
"""

import argparse
import html
import re
import sys
from pathlib import Path
from string import Template
from urllib.parse import unquote

from markdown_it import MarkdownIt

_ASSETS = Path(__file__).parent.parent / "assets"
# Each style is assets/styles/<name>.css over base.css, with a JavaScript expression for the
# Mermaid theme that suits it.
MERMAID_THEMES = {
    "api": 'matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "default"',
    "report": '"default"',
}

_CONTENT_START = '<main class="content">'
_METHOD = "GET|POST|PUT|PATCH|DELETE"
# GitHub's alerts, written as a quote that opens with `[!NOTE]`.
_ALERT = re.compile(r"<blockquote>\n<p>\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\n")
# A macro kept for the document's Confluence page means nothing in a browser.
_CONFLUENCE_MACRO = re.compile(
    r"(?:<div>)?<ac:structured-macro\b.*?</ac:structured-macro>(?:</div>)?", re.DOTALL
)
# A fenced block or an inline code span; its content shows on the page as written.
_CODE = re.compile(
    r"^[ \t]*(`{3,}|~{3,})[^\n]*\n(.*?)^[ \t]*\1[ \t]*$|(?<!`)(`+)([^`\n]+)\3(?!`)",
    re.MULTILINE | re.DOTALL,
)


def render(document: str, style: str = "api") -> str:
    """The whole HTML page for one Markdown document."""
    document = _drop_macros(document)
    # CommonMark plus tables, so the page nests and breaks blocks where GitHub does.
    body = MarkdownIt("commonmark", {"html": True}).enable("table").render(document)
    # The page has its own table of contents beside the text.
    body = body.replace("<p>[[<em>TOC</em>]]</p>\n", "")
    body = _ALERT.sub(
        lambda match: (
            f'<blockquote class="alert alert-{match[1].lower()}">\n'
            f"<p><strong>{match[1].capitalize()}</strong><br>\n"
        ),
        body,
    )
    body, toc = _add_anchors(body)
    body = _resolve_links(body)
    body, diagram_count = re.subn(
        r'<pre><code class="language-mermaid">(.*?)</code></pre>',
        r'<pre class="mermaid">\1</pre>',
        body,
        flags=re.DOTALL,
    )
    body = _add_method_badges(body)
    body = body.replace("<table>", '<div class="table-wrap">\n<table>')
    body = body.replace("</table>", "</table>\n</div>")

    is_chinese = bool(re.search(r"[\u4e00-\u9fff]", document))
    title = re.search(r"^# (.+)$", document, re.MULTILINE)
    return _read_template("page").substitute(
        lang="zh-Hant" if is_chinese else "en",
        title=html.escape(title.group(1)) if title else "",
        css="".join((_ASSETS / "styles" / f"{name}.css").read_text() for name in ("base", style)),
        scripts=_read_template("mermaid").substitute(theme=MERMAID_THEMES[style])
        if diagram_count
        else "",
        toc_label="目錄" if is_chinese else "Contents",
        toc=toc,
        body=body,
    )


def verify(document: str, page: str) -> list[str]:
    """What is wrong with a rendered page; empty when it matches its document."""
    problems = []
    source = _strip_markdown(document)
    content = page.split(_CONTENT_START, 1)[1]
    rendered = _strip_markup(html.unescape(_strip_tags(content)))
    if source != rendered:
        pairs = enumerate(zip(source, rendered, strict=False))
        at = next((i for i, (a, b) in pairs if a != b), min(len(source), len(rendered)))
        nearby = slice(max(at - 30, 0), at + 30)
        problems.append(
            f"text differs near: Markdown {source[nearby]!r} / HTML {rendered[nearby]!r}"
        )
    # The comparison ignores pipes, so a table left as text needs its own check.
    prose = re.sub(r"<pre.*?</pre>|<code>.*?</code>", "", content, flags=re.DOTALL)
    problems += [
        f"not a table, check its header separator: {row!r}"
        for row in re.findall(r"^(?:<p>|<li>)?\s*(\|.*)", prose, re.MULTILINE)
    ]
    links = {unquote(link) for link in re.findall(r'href="#([^"]+)"', page)}
    anchors = set(re.findall(r'id="([^"]+)"', page))
    return problems + [f"broken link #{link}" for link in sorted(links - anchors)]


def _read_template(name: str) -> Template:
    return Template((_ASSETS / "templates" / f"{name}.html").read_text().rstrip("\n"))


def _add_anchors(body: str) -> tuple[str, str]:
    """Give each heading its GitHub anchor, and list h1-h3 as the table of contents."""
    counts: dict[str, int] = {}
    toc = []

    def add_anchor(match: re.Match[str]) -> str:
        level, text = match.groups()
        plain = html.unescape(_strip_tags(text)).lower()
        slug = re.sub(r"[^\w\- ]", "", plain).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        anchor = f"{slug}-{count}" if count else slug
        if int(level) <= 3:
            toc.append(f'  <a class="level-{level}" href="#{anchor}">{text}</a>')
        return f'<h{level} id="{anchor}">{text}</h{level}>'

    body = re.sub(r"<h([1-6])>(.*?)</h\1>", add_anchor, body)
    return body, "\n".join(toc)


def _resolve_links(body: str) -> str:
    """Point a hand-written anchor at the heading it means.

    `#get-api-users` hyphenates the path in `GET /api/users`, which GitHub runs
    together as `get-apiusers`, so an unknown anchor is matched on letters and digits.
    """
    anchors = re.findall(r'<h[1-6] id="([^"]+)"', body)
    loose = {re.sub(r"[\W_]", "", anchor): anchor for anchor in reversed(anchors)}

    def resolve(match: re.Match[str]) -> str:
        slug = unquote(match[1])
        if slug in anchors:
            return match[0]
        anchor = loose.get(re.sub(r"[\W_]", "", slug.lower()), match[1])
        return f'href="#{anchor}"'

    return re.sub(r'(?<=<a )href="#([^"]+)"', resolve, body)


def _add_method_badges(body: str) -> str:
    """Colour the HTTP method of an endpoint line under a heading, or alone in a table cell."""

    def badge(method: str) -> str:
        return f'<span class="method method-{method.lower()}">{method}</span>'

    body = re.sub(
        rf"(</h3>\n)<p><code>({_METHOD}) ([^<]+)</code></p>",
        lambda match: (
            f'{match[1]}<div class="endpoint">{badge(match[2])}'
            f'<code class="path">{match[3]}</code></div>'
        ),
        body,
    )
    return re.sub(
        rf"<td><code>({_METHOD})</code></td>", lambda match: f"<td>{badge(match[1])}</td>", body
    )


def _drop_macros(document: str) -> str:
    """Remove Confluence macros, except those shown as code samples."""
    parts, end = [], 0
    for code in _CODE.finditer(document):
        parts += [_CONFLUENCE_MACRO.sub("", document[end : code.start()]), code[0]]
        end = code.end()
    return "".join([*parts, _CONFLUENCE_MACRO.sub("", document[end:])])


def _strip_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text)


def _strip_markup(text: str) -> str:
    """Drop Markdown's punctuation and all whitespace, so only the words are compared."""
    return re.sub(r"[`*_#|>\\\s-]", "", text)


def _strip_markdown(document: str) -> str:
    """Reduce a document to the words its page should show."""
    document = _drop_macros(document)
    code: list[str] = []

    def set_aside(match: re.Match[str]) -> str:
        code.append(match[2] if match[1] else match[4])
        return f"\0{len(code) - 1}\0"

    document = _CODE.sub(set_aside, document)
    # In order: list numbers go before <summary>, whose text may start with a number.
    for pattern, replacement in (
        (r"(?m)^\[\[_TOC_\]\][ \t]*$", ""),
        (r"(?m)^> \[!(\w+)\][ \t]*$", lambda match: match[1].capitalize()),
        (r"(?m)^\s*\d+\.\s+", ""),
        (r"</?(?:details|summary|br)\b[^>]*>", ""),
        (r"!\[[^\]]*\]\([^)]*\)", ""),
        (r"\[([^\]]*)\]\([^)]*\)", r"\1"),
    ):
        document = re.sub(pattern, replacement, document)
    document = re.sub(r"\0(\d+)\0", lambda match: code[int(match[1])], document)
    return _strip_markup(document)


def main() -> int:
    """Render the document named on the command line; 1 when the check fails."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("document", type=Path, help="the .md file")
    parser.add_argument("--style", choices=sorted(MERMAID_THEMES), default="api")
    arguments = parser.parse_args()
    if arguments.document.suffix != ".md":
        parser.error("the document must be a .md file")

    document = arguments.document.read_text(encoding="utf-8")
    page = render(document, arguments.style)
    target = arguments.document.with_suffix(".html")
    target.write_text(page, encoding="utf-8")
    problems = verify(document, page)
    for problem in problems:
        print(f"{target}: {problem}", file=sys.stderr)
    if not problems:
        print(f"{target}: rendered and verified")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
