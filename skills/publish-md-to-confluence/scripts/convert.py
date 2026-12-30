"""Turn a repository's Markdown into the body of a Confluence page.

md2cf does the basic conversion. This module adds what Confluence needs on top:
working in-page links, a table of contents, note and expand panels, sized images, fitted
table columns, and badges for API endpoints. It knows nothing about the network,
git or credentials.
"""

import html
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from itertools import zip_longest
from pathlib import Path
from unicodedata import east_asian_width
from urllib.parse import quote, unquote

from md2cf.document import get_page_data_from_lines
from PIL import Image

# The page body, which every table fills and no image exceeds.
BODY_WIDTH = 760
# A portrait image as wide as the body would run several screens.
MAX_PORTRAIT_WIDTH = 400

METHOD_COLOURS = {
    "GET": "Blue",
    "POST": "Green",
    "PUT": "Yellow",
    "PATCH": "Purple",
    "DELETE": "Red",
}

# GitHub's alerts (`> [!NOTE]`) and the panel macros that look like them.
PANELS = {
    "NOTE": "info",
    "TIP": "tip",
    "IMPORTANT": "note",
    "WARNING": "warning",
    "CAUTION": "warning",
}

_MACRO_END = "</ac:structured-macro>"
_FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,}).*?^[ \t]*\1[ \t]*$", re.MULTILINE | re.DOTALL)
# A fenced block or an inline code span.
_CODE = re.compile(rf"{_FENCE.pattern}|(?<!`)(`+)[^`\n]+\2(?!`)", _FENCE.flags)
# A line break between two Chinese or Japanese characters, or the punctuation and
# inline markup around them. `_NO_SPACE` marks it until md2cf has joined the lines.
_CJK = r"[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]"
_CJK_LINE_BREAK = re.compile(
    rf"({_CJK}[,.:;!?)*_`~]*(?:\]\([^)\s]*\)[,.:;!?)*_~]*)?\n[ \t>]*)(?=[(*_`~\[]*{_CJK})"
)
_NO_SPACE = "\ue000"
_CODE_SAMPLE = re.compile(r"<!\[CDATA\[.*?\]\]>", re.DOTALL)
_TABLE = re.compile(r"<table>.*?</table>", re.DOTALL)
_HEADING = re.compile(r"^#{1,6}[ \t]+(.+?)[ \t]*$", re.MULTILINE)
_FRONT_MATTER_AND_TITLE = re.compile(r"\A(?:---\n.*?\n---\n)?\s*(?:# [^\n]*\n)?", re.DOTALL)
_ALERT = re.compile(rf"<blockquote>\s*<p>\[!({'|'.join(PANELS)})\]\s*(.*?)</blockquote>", re.DOTALL)
_DETAILS_START = re.compile(
    r"^[ \t]*<details[^>]*>(?:\s*<summary>(.*?)</summary>)?", re.MULTILINE | re.DOTALL
)
_DETAILS_END = re.compile(r"</details>[ \t]*$", re.MULTILINE)
_ENDPOINT = re.compile(rf"<(h3|p|td)><code>({'|'.join(METHOD_COLOURS)})(?: ([^<]+))?</code></\1>")


class ImageError(Exception):
    """The document uses an image its Confluence page cannot show."""


@dataclass
class Page:
    """A page ready to publish: storage-format body and the images it shows."""

    title: str
    body: str
    images: dict[str, Path]


def convert(file: Path, title: str | None = None, changed: str | None = None) -> Page:
    """Convert one document, titled by its front matter or H1 unless `title` is given.

    Raises:
        ImageError: The document uses an image its page cannot show.
    """
    markdown = file.read_text(encoding="utf-8")
    if changed:
        markdown = _add_changed_date(markdown, changed)
    markdown = _convert_in_page_links(markdown)
    # md2cf's parser prints a table inside a list item as text, so move it out.
    # shortcut: this splits the list, and a numbered one restarts at 1; move the
    # table out in the source if that matters.
    markdown = _edit_outside(
        _FENCE, markdown, lambda text: re.sub(r"^[ \t]+\|", "|", text, flags=re.MULTILINE)
    )
    # md2cf escapes a bare macro but passes one inside a <div>.
    markdown = _edit_outside(
        _CODE, markdown, lambda text: text.replace("[[_TOC_]]", f"<div>{_toc(3)}</div>")
    )
    markdown, summaries = _mark_details(markdown)
    markdown = _edit_outside(
        _FENCE, markdown, lambda text: _CJK_LINE_BREAK.sub(rf"\1{_NO_SPACE}", text)
    )

    document = get_page_data_from_lines(
        markdown.splitlines(keepends=True), remove_text_newlines=True
    )
    title = title or document.title or file.stem
    images = _collect_images(file.parent, document.attachments)
    body = document.body.replace(f" {_NO_SPACE}", "").replace(_NO_SPACE, "")
    body = _size_images(_drop_title(body, title), images)
    body = _ALERT.sub(_make_panel, body)
    body = _make_expands(body, summaries)
    body = _edit_outside(_CODE_SAMPLE, body, lambda text: _TABLE.sub(_fit_table, text))
    if _ENDPOINT.search(body):
        body = _edit_outside(
            _CODE_SAMPLE, body, lambda text: _ENDPOINT.sub(_add_method_badge, text)
        )
        # Three levels would list every endpoint before the document starts.
        body = body.replace(_toc(3), _toc(2))
    return Page(title, body, images)


def display_width(image: Path) -> int:
    """The width an image is shown at: its own, capped by orientation."""
    with Image.open(image) as opened:
        width, height = opened.size
    return min(width, MAX_PORTRAIT_WIDTH if height > width else BODY_WIDTH)


def read_title(file: Path) -> str:
    """The title a document is published under unless one is given."""
    lines = file.read_text(encoding="utf-8").splitlines(keepends=True)
    return get_page_data_from_lines(lines).title or file.stem


def find_anchor(file: Path, slug: str) -> str | None:
    """Confluence's anchor for a heading of a document, from its GitHub anchor."""
    return _anchor_finder(file.read_text(encoding="utf-8"))(slug)


def replace_links(body: str, replace: Callable[[str], str]) -> str:
    """Pass every link target outside code samples through `replace`."""

    def replace_link(match: re.Match[str]) -> str:
        return f'href="{html.escape(replace(html.unescape(match.group(1))))}"'

    return _edit_outside(
        _CODE_SAMPLE, body, lambda text: re.sub(r'(?<=<a )href="([^"]*)"', replace_link, text)
    )


def _edit_outside(skipped: re.Pattern[str], text: str, edit: Callable[[str], str]) -> str:
    """Apply `edit` to everything between the matches of `skipped`."""
    parts, end = [], 0
    for match in skipped.finditer(text):
        parts += [edit(text[end : match.start()]), match.group()]
        end = match.end()
    return "".join([*parts, edit(text[end:])])


def _add_changed_date(markdown: str, changed: str) -> str:
    """Put the date under the title, unless the opening already states one."""
    start = _FRONT_MATTER_AND_TITLE.match(markdown).end()
    head, rest = markdown[:start], markdown[start:]
    opening = _HEADING.split(rest, maxsplit=1)[0]
    if re.search(r"更新日期|last updated", opening, re.IGNORECASE):
        return markdown
    is_chinese = len(re.findall(r"[\u4e00-\u9fff]", rest)) > len(re.findall(r"[A-Za-z]+", rest))
    label = "更新日期：" if is_chinese else "Last updated: "
    return f"{head}\n{label}{changed}\n\n{rest}"


def _convert_in_page_links(markdown: str) -> str:
    """Point `[text](#anchor)` at Confluence's anchor for the same heading."""
    find = _anchor_finder(markdown)

    def convert_link(match: re.Match[str]) -> str:
        anchor = find(match.group(1))
        if anchor is None:
            print(f"  warning: no heading for link #{unquote(match.group(1))}", file=sys.stderr)
            return match.group()
        return f"](#{anchor})"

    return _edit_outside(
        _CODE, markdown, lambda text: re.sub(r"\]\(#([^)\s]+)\)", convert_link, text)
    )


def _anchor_finder(markdown: str) -> Callable[[str], str | None]:
    """A lookup from a link's GitHub anchor to Confluence's, URL-encoded."""
    anchors = _map_anchors(markdown)
    # A hand-written anchor may hyphenate a path that GitHub runs together
    # (`get-api-users` for `GET /api/users`), so also match on letters and digits.
    loose = {re.sub(r"[\W_]", "", slug): anchor for slug, anchor in reversed(anchors.items())}

    def find(slug: str) -> str | None:
        slug = unquote(slug)
        anchor = anchors.get(slug) or loose.get(re.sub(r"[\W_]", "", slug.lower()))
        return anchor and quote(anchor, safe="-.")

    return find


def _map_anchors(markdown: str) -> dict[str, str]:
    """Map each heading's GitHub anchor to Confluence's.

    `GET /api/users` is `get-apiusers` on GitHub and `GET-/api/users` here; a
    repeated heading gets `-1` there and `.1` here.
    """
    anchors: dict[str, str] = {}
    counts: dict[str, int] = {}
    for heading in _HEADING.findall(_FENCE.sub("", markdown)):
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).replace("`", "").replace("**", "")
        slug = re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")
        anchor = re.sub(r"\s+", "-", text)
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        anchors[f"{slug}-{count}" if count else slug] = f"{anchor}.{count}" if count else anchor
    return anchors


def _collect_images(folder: Path, sources: list[Path]) -> dict[str, Path]:
    """Map each image's file name, which is all Confluence identifies it by, to its file.

    Raises:
        ImageError: An image is an SVG, or two different images share a file name.
    """
    images: dict[str, Path] = {}
    for source in sources:
        image = folder / source
        if image.suffix.lower() == ".svg":
            raise ImageError(f"Confluence does not show SVG, link a PNG instead: {image}")
        if images.setdefault(image.name, image) != image:
            raise ImageError(f"two images share a file name: {images[image.name]} and {image}")
    return images


def _drop_title(body: str, title: str) -> str:
    """Remove an opening H1 that repeats the title Confluence already shows."""
    match = re.match(r"\s*<h1>(.*?)</h1>\s*", body, re.DOTALL)
    if match and html.unescape(re.sub(r"<[^>]+>", "", match.group(1))).strip() == title.strip():
        return body[match.end() :]
    return body


def _size_images(body: str, images: dict[str, Path]) -> str:
    """Centre every image and set its width, or the editor shows it at full size."""

    def set_width(match: re.Match[str]) -> str:
        attributes = re.sub(r'\s+ac:(width|align|layout)="[^"]*"', "", match.group(1))
        width = display_width(images[match.group(3)])
        return (
            f'<ac:image ac:align="center" ac:layout="center" ac:width="{width}"{attributes}>'
            f"{match.group(2)}"
        )

    return re.sub(r'<ac:image([^>]*)>(\s*<ri:attachment ri:filename="([^"]+)")', set_width, body)


def _make_panel(match: re.Match[str]) -> str:
    kind, text = match.groups()
    return _macro(PANELS[kind], f"<ac:rich-text-body><p>{text}</ac:rich-text-body>")


def _mark_details(markdown: str) -> tuple[str, list[str]]:
    """Swap <details> tags for marker paragraphs, since md2cf skips Markdown inside HTML."""
    summaries: list[str] = []

    def mark_start(match: re.Match[str]) -> str:
        summary = re.sub(r"<[^>]+>", "", match.group(1) or "")
        summaries.append(html.unescape(summary).strip())
        return f"\n\nEXPANDSTART{len(summaries) - 1}\n\n"

    def mark(text: str) -> str:
        return _DETAILS_END.sub("\n\nEXPANDEND\n\n", _DETAILS_START.sub(mark_start, text))

    return _edit_outside(_FENCE, markdown, mark), summaries


def _make_expands(body: str, summaries: list[str]) -> str:
    """Turn the markers from `_mark_details` into Confluence's expand macro."""
    # The macro is split at its body, which is the content between the two markers.
    for index, summary in enumerate(summaries):
        title = _parameter("title", html.escape(summary, quote=False)) if summary else ""
        start = _macro("expand", title, "<ac:rich-text-body>").removesuffix(_MACRO_END)
        body = body.replace(f"<p>EXPANDSTART{index}</p>", start)
    return body.replace("<p>EXPANDEND</p>", f"</ac:rich-text-body>{_MACRO_END}")


def _fit_table(match: re.Match[str]) -> str:
    """Size columns by their text, and join a row that fills only its first cell."""
    table = match.group()
    rows = [
        re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.DOTALL)
        for row in re.findall(r"<tr>(.*?)</tr>", table, re.DOTALL)
    ]
    count = len(rows[0])
    widths = [max(map(_text_width, column)) for column in zip_longest(*rows, fillvalue="")]
    columns = "".join(
        f'<col style="width: {BODY_WIDTH * width // sum(widths)}.0px;" />' for width in widths
    )
    table = re.sub(
        rf"<tr>\s*<td>([^\n]+)</td>\s*(?:<td></td>\s*){{{count - 1}}}</tr>",
        rf'<tr><td colspan="{count}">\1</td></tr>',
        table,
    )
    return table.replace(
        "<table>",
        f'<table data-table-width="{BODY_WIDTH}" data-layout="center"><colgroup>{columns}</colgroup>',
    )


def _text_width(cell: str) -> int:
    """Estimate the pixels a cell needs, counting long text as wrapped."""
    text = html.unescape(re.sub(r"<[^>]+>", "", cell))
    characters = sum(2 if east_asian_width(character) in "WF" else 1 for character in text)
    # 9px a character and 32px for padding and code borders; a longer cell
    # counts as 30 characters, or it would squeeze the short columns until they break.
    return 9 * min(max(characters, 8), 30) + 32


def _add_method_badge(match: re.Match[str]) -> str:
    tag, method, path = match.groups()
    badge = _macro(
        "status", _parameter("title", method), _parameter("colour", METHOD_COLOURS[method])
    )
    return f"<{tag}>{badge}{f' <code>{path}</code>' if path else ''}</{tag}>"


def _toc(levels: int) -> str:
    return _macro("toc", _parameter("maxLevel", levels))


def _macro(name: str, *content: str) -> str:
    return f'<ac:structured-macro ac:name="{name}">{"".join(content)}{_MACRO_END}'


def _parameter(name: str, value: str | int) -> str:
    return f'<ac:parameter ac:name="{name}">{value}</ac:parameter>'
