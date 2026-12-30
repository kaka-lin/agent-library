"""Tests for md2html: a page renders as GitHub would, and verifies against its document.

Run from the repository root:
    uv run --with pytest --with markdown-it-py pytest skills/docs/doc-to-html
"""

import md2html
import pytest

MERMAID_DOC = """# Flow

```mermaid
flowchart LR
  A[agent<br/>writes] -->|calls| B[(store)]
```

After the diagram.
"""

DETAILS_DOC = """# Steps

<details>
<summary>Voice the script</summary>

The whole script is voiced **once**:

- one audio file
- timings per line

</details>
"""

PLAIN_DOC = """# API

## Endpoint

| Field | Type |
| --- | --- |
| `id` | string |

```json
{"id": "abc"}
```
"""


def test_mermaid_block_renders_as_diagram_source() -> None:
    page = md2html.render(MERMAID_DOC)

    assert '<pre class="mermaid">' in page
    assert "language-mermaid" not in page
    assert "mermaid.esm.min.mjs" in page
    assert md2html.verify(MERMAID_DOC, page) == []


def test_page_without_mermaid_loads_no_script() -> None:
    page = md2html.render(PLAIN_DOC)

    assert "mermaid.esm.min.mjs" not in page
    assert md2html.verify(PLAIN_DOC, page) == []


def test_markdown_inside_details_is_rendered() -> None:
    page = md2html.render(DETAILS_DOC)

    assert "<details>" in page
    assert "<summary>Voice the script</summary>" in page
    assert "<strong>once</strong>" in page
    assert "<li>one audio file</li>" in page
    assert md2html.verify(DETAILS_DOC, page) == []


def test_verify_still_catches_missing_text() -> None:
    page = md2html.render(DETAILS_DOC).replace("timings per line", "")

    assert md2html.verify(DETAILS_DOC, page) != []


def test_numbered_summary_verifies() -> None:
    # A summary's leading "4. " is text, not a list number.
    doc = (
        '# Flow\n\n<details markdown="1">\n<summary>4. Voice the script</summary>\n\n'
        "1. Send the whole script\n2. Keep each line's timing\n\n</details>\n"
    )

    assert md2html.verify(doc, md2html.render(doc)) == []


def test_image_verifies() -> None:
    # An <img> contributes no text, so its alt must not count on the Markdown side.
    doc = "# Flow\n\n![One round of the chat](images/flow.svg)\n\nAfter the image.\n"

    assert md2html.verify(doc, md2html.render(doc)) == []


def test_report_style_swaps_the_look_but_not_the_text():
    api, report = (md2html.render(MERMAID_DOC, style) for style in ("api", "report"))
    for page, follows_system in ((api, True), (report, False)):
        assert "--bg: #ffffff" in page
        assert ("--bg: #0f1216" in page) == follows_system
        assert ('matchMedia("(prefers-color-scheme: dark)")' in page) == follows_system
    assert api.split("<main", 1)[1] == report.split("<main", 1)[1]
    assert md2html.verify(MERMAID_DOC, report) == []


CONFLUENCE_MACRO_DOC = """# Report

<div><ac:structured-macro ac:name="toc"><ac:parameter ac:name="maxLevel">3</ac:parameter></ac:structured-macro></div>

Body text.

`<ac:structured-macro>sample</ac:structured-macro>`
"""


def test_confluence_macro_is_dropped_from_the_page():
    page = md2html.render(CONFLUENCE_MACRO_DOC)
    assert "<ac:" not in page and "maxLevel" not in page
    assert "<code>&lt;ac:structured-macro&gt;sample&lt;/ac:structured-macro&gt;</code>" in page
    assert md2html.verify(CONFLUENCE_MACRO_DOC, page) == []


def test_difference_near_the_start_is_still_shown():
    # The text must run well past the 30 characters shown on each side of the difference.
    tail = "\n\n" + "more text " * 10
    problems = md2html.verify("# A\n\nxyz" + tail, md2html.render("# A\n\nxyw" + tail))
    assert problems and "xyz" in problems[0] and "xyw" in problems[0]


@pytest.mark.parametrize(
    ("markdown", "expected"),
    [
        ("Intro:\n| A | B |\n| --- | --- |\n| 1 | 2 |\n", "<td>1</td>"),
        ("Intro:\n- one\n- two\n", "<li>one</li>"),
        ("- one\n  - sub\n", "<li>one\n<ul>\n<li>sub</li>"),
        ("1. one\n\n    ```bash\n    ls\n    ```\n", '<code class="language-bash">ls\n'),
        ("```text\n1. a\n2. b\n```\n", "1. a\n2. b"),
        ("````markdown\n```bash\nls\n```\n````\n", "```bash\nls\n```"),
        ("Write `[text](url)` here.\n", "<code>[text](url)</code>"),
        ("| A |\n| --- |\n| x<br>y |\n", "<td>x<br>y</td>"),
        ("[去](#中文)\n\n## 中文\n", '<h2 id="中文">'),
        ("[go](#deep)\n\n#### Deep\n", '<h4 id="deep">'),
    ],
)
def test_github_markdown_renders_and_verifies(markdown, expected):
    page = md2html.render(markdown)
    assert expected in page
    assert md2html.verify(markdown, page) == []


def test_hyphenated_endpoint_link_reaches_its_heading():
    doc = "[users](#get-api-users)\n\n## `GET /api/users`\n"
    page = md2html.render(doc)
    assert '<a href="#get-apiusers">users</a>' in page
    assert md2html.verify(doc, page) == []


def test_alerts_become_callouts_and_quotes_stay():
    doc = "> [!IMPORTANT]\n> Stop **here**.\n\n> Quote.\n\n`> [!NOTE]`\n"
    page = md2html.render(doc)
    callout = '<blockquote class="alert alert-important">\n<p><strong>Important</strong><br>\nStop'
    assert callout in page
    assert "<blockquote>\n<p>Quote." in page
    assert "<code>&gt; [!NOTE]</code>" in page
    assert md2html.verify(doc, page) == []


def test_toc_marker_is_dropped_outside_code():
    doc = "# T\n\n[[_TOC_]]\n\n```text\n[[_TOC_]]\n```\n"
    page = md2html.render(doc)
    assert page.count("TOC") == 1
    assert md2html.verify(doc, page) == []


def test_table_without_a_separator_is_reported():
    markdown = "| A | B |\n| 1 | 2 |\n"
    assert "not a table" in md2html.verify(markdown, md2html.render(markdown))[0]
