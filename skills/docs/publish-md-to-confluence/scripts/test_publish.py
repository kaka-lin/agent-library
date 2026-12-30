"""Tests for the Markdown conversion and the updated date.

Run from the repository root:
    uv run --no-project --with pytest --with md2cf --with pillow --with requests \
        pytest skills/docs/publish-md-to-confluence
"""

import re
import subprocess
from datetime import date
from pathlib import Path

import pytest
from convert import ImageError, Page, convert
from PIL import Image
from publish import find_changed_date, find_repository_url, link_files, upload_images


def git(folder: Path, *arguments: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(["git", "-C", folder, *identity, *arguments], check=True, capture_output=True)


@pytest.fixture
def convert_text(tmp_path):
    def run(markdown: str, **options: str) -> Page:
        file = tmp_path / "doc.md"
        file.write_text(markdown, encoding="utf-8")
        return convert(file, **options)

    return run


def test_table_in_a_list_renders_and_fenced_rows_stay(convert_text):
    body = convert_text(
        "- Item\n\n  | a | b |\n  | --- | --- |\n  | 1 | 2 |\n\n```text\n  | kept |\n```\n"
    ).body
    assert "<table " in body
    assert "  | kept |" in body


def test_only_a_heading_that_repeats_the_title_is_dropped(convert_text):
    assert "<h1>" not in convert_text("# Q&A `v2`\n\nText.\n", title="Q&A v2").body
    assert "<h1>Intro</h1>" in convert_text("# Intro\n\nText.\n", title="Page").body


LINKS = """[users](#get-api-users) [second](#notes-1) [release](#release_notes) [gone](#missing)

## `GET /api/users`

## Notes

## Notes

## Release notes

## release_notes

```text
## Not a heading
[kept](#notes)
```
"""


def test_in_page_links_use_confluence_anchors(convert_text, capsys):
    body = convert_text(LINKS).body
    for anchor in ("GET-%2Fapi%2Fusers", "Notes.1", "release_notes", "missing"):
        assert f'href="#{anchor}"' in body
    assert "[kept](#notes)" in body
    assert capsys.readouterr().err == "  warning: no heading for link #missing\n"


def test_toc_marker_becomes_a_macro_outside_code(convert_text):
    body = convert_text(
        "# T\n\n[[_TOC_]]\n\n`[[_TOC_]]` `[x](#t)`\n\n```text\n[[_TOC_]]\n```\n"
    ).body
    assert body.count('ac:name="toc"') == 1
    assert body.count("[[_TOC_]]") == 2
    assert "<code>[x](#t)</code>" in body


def test_wrapped_lines_join_but_code_keeps_its_lines(convert_text):
    body = convert_text(
        "one\ntwo\n\n這一節\n講的,\n就是 **記憶**\n系統\nAPI\n\n```text\n甲\n乙\n```\n"
    ).body
    assert "one two" in body
    assert "這一節講的,就是 <strong>記憶</strong>系統 API" in body
    assert "甲\n乙" in body


@pytest.mark.parametrize(
    ("size", "width"), [((64, 32), 64), ((1600, 800), 760), ((900, 1600), 400)]
)
def test_images_are_sized(convert_text, tmp_path, size, width):
    Image.new("RGB", size).save(tmp_path / "flow.png")
    page = convert_text("![Flow](flow.png)\n")
    assert f'ac:width="{width}"' in page.body
    assert page.images == {"flow.png": tmp_path / "flow.png"}


@pytest.mark.parametrize(
    ("markdown", "reason"),
    [
        ("![A](a/flow.png) ![B](b/flow.png)\n", "share a file name"),
        ("![A](flow.svg)\n", "SVG"),
    ],
)
def test_images_confluence_cannot_show_are_refused(convert_text, markdown, reason):
    with pytest.raises(ImageError, match=reason):
        convert_text(markdown)


def test_an_image_used_twice_is_fine(convert_text, tmp_path):
    Image.new("RGB", (8, 8)).save(tmp_path / "flow.png")
    assert convert_text("![A](flow.png)\n\n![B](./flow.png)\n").body.count("<ac:image") == 2


@pytest.mark.parametrize(
    ("markdown", "start"),
    [
        ("# API\n\nSome text here.\n", "<h1>API</h1>\n<p>Last updated: 2026-12-17</p>"),
        ("# 資料\n\n這是一份中文文件。\n", "<h1>資料</h1>\n<p>更新日期：2026-12-17</p>"),
        ("---\ntitle: X\n---\n# API\n\nText.\n", "<h1>API</h1>\n<p>Last updated: 2026-12-17</p>"),
        ("Text only.\n", "<p>Last updated: 2026-12-17</p>"),
        (
            "# 匯出訂單\n\n狀態：草案｜更新日期：2026-12-28\n",
            "<h1>匯出訂單</h1>\n<p>狀態：草案｜更新日期：2026-12-28</p>",
        ),
    ],
)
def test_updated_date_shows_once_under_the_title(convert_text, markdown, start):
    body = convert_text(markdown, title="Page", changed="2026-12-17").body
    assert body.startswith(start)
    assert body.count("2026-12") == 1


API = """# API

[[_TOC_]]

| Tag | Method | Path |
| --- | --- | --- |
| **Users** | | |
| `users` | `GET` | `/api/users` |
| `users` | `POST` |

### `DELETE /api/users`
"""


def test_api_document_gets_badges_and_a_fitted_table(convert_text):
    page = convert_text(API)
    for method, colour in (("GET", "Blue"), ("POST", "Green"), ("DELETE", "Red")):
        assert (
            f'"title">{method}</ac:parameter><ac:parameter ac:name="colour">{colour}<' in page.body
        )
    assert "</ac:structured-macro> <code>/api/users</code></h3>" in page.body
    assert '<td colspan="3"><strong>Users</strong></td>' in page.body
    assert page.body.count("<col ") == 3
    assert '"maxLevel">2<' in page.body


def test_html_in_an_api_code_sample_is_left_alone(convert_text):
    sample = "<table></table>\n<td><code>GET</code></td>"
    assert sample in convert_text(f"{API}\n```html\n{sample}\n```\n").body


def test_tables_share_one_width_and_columns_follow_their_text(convert_text):
    body = convert_text(
        f"| a | b |\n| --- | --- |\n| GET | {'字' * 50} |\n\n| c |\n| --- |\n| 1 |\n"
    ).body
    assert body.count('data-table-width="760"') == body.count("<table ") == 2
    short, long, only = map(int, re.findall(r'<col style="width: (\d+)', body))
    assert short < long
    assert only == 760


def test_alerts_become_panels_and_quotes_stay(convert_text):
    body = convert_text("> [!NOTE]\n> One\n> two.\n\nText.\n\n> [!CAUTION]\n> Hot.\n").body
    for name, text in (("info", "One two."), ("warning", "Hot.")):
        assert f'ac:name="{name}"><ac:rich-text-body><p>{text}</p>' in body
    assert "[!" not in body
    assert "<blockquote>" in convert_text("> Quote.\n").body


def test_collapsible_blocks_become_expand_macros(convert_text):
    block = '<details markdown="1">\n<summary>1. Voice & <b>cut</b></summary>\n\nRun **once**.\n\n- a\n\n</details>\n'
    body = convert_text(f"{block}\n{block}\nAfter `<details>`.\n\n```html\n{block}```\n").body
    title = '<ac:parameter ac:name="title">1. Voice &amp; cut</ac:parameter>'
    assert body.count(f'ac:name="expand">{title}<ac:rich-text-body>') == 2
    assert body.count("</ac:rich-text-body></ac:structured-macro>") == 2
    assert body.count("Run <strong>once</strong>.") == 2
    assert block.strip() in body
    assert "<code>&lt;details&gt;</code>" in body


def test_collapsible_block_without_a_summary_has_no_title(convert_text):
    body = convert_text("<details>\n\nText.\n\n</details>\n").body
    assert 'ac:name="expand"><ac:rich-text-body>' in body
    assert "details" not in body


def test_changed_date_comes_from_git(tmp_path: Path, monkeypatch):
    file = tmp_path / "doc.md"
    file.write_text("first\n")
    today = date.today().isoformat()
    assert find_changed_date(file) is None
    git(tmp_path, "init")
    assert find_changed_date(file) == today
    git(tmp_path, "add", "doc.md")
    monkeypatch.setenv("GIT_COMMITTER_DATE", "2026-01-02T12:00:00")
    git(tmp_path, "commit", "--no-gpg-sign", "-m", "doc")
    assert find_changed_date(file) == "2026-01-02"
    file.write_text("second\n")
    assert find_changed_date(file) == today


@pytest.fixture
def repository(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/API.md").write_text("# Sample API\n\n## `GET /api/users`\n")
    (tmp_path / "docs/DRAFT.md").write_text("# Draft\n")
    (tmp_path / "app.py").write_text("")
    git(tmp_path, "init")
    git(tmp_path, "remote", "add", "origin", "git@gitlab.example.com:team/app.git")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "--no-gpg-sign", "-m", "x")
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    return tmp_path


def test_links_point_at_pages_or_the_repository(repository, convert_text, capsys):
    class FakeConfluence:
        site = "https://x.atlassian.net/wiki"

        def find_page(self, space_id, title):
            return {"_links": {"webui": "/pages/7"}} if title == "Sample API" else None

    body = convert_text(
        "[a](API.md) [b](API.md#get-apiusers) [c](DRAFT.md#x) [d](../app.py) [e](../docs/)\n"
        "[f](https://e.com) [g](#a) [h](gone.md)\n\n# A\n\n"
        '```html\n<a href="API.md">\n```\n'
    ).body
    body = link_files(FakeConfluence(), "1", repository / "docs/ARCHITECTURE.md", body)
    blob = "https://gitlab.example.com/team/app/-/blob/main"
    assert re.findall(r'<a href="([^"]+)"', body) == [
        "https://x.atlassian.net/wiki/pages/7",
        "https://x.atlassian.net/wiki/pages/7#GET-%2Fapi%2Fusers",
        f"{blob}/docs/DRAFT.md#x",
        f"{blob}/app.py",
        "https://gitlab.example.com/team/app/-/tree/main/docs",
        "https://e.com",
        "#A",
        "gone.md",
        "API.md",
    ]
    assert capsys.readouterr().err == "  warning: no file for link gone.md\n"


@pytest.mark.parametrize(
    "remote",
    [
        "https://user:token@github.com/a/b.git",
        "ssh://git@github.com:22/a/b.git",
        "git@github.com:a/b",
    ],
)
def test_repository_url_hides_credentials(repository, remote, capsys):
    git(repository, "remote", "set-url", "origin", remote)
    assert find_repository_url(repository / "app.py") == "https://github.com/a/b/blob/main/app.py"
    (repository / "new.py").write_text("")
    find_repository_url(repository / "new.py")
    assert "not on origin/main yet" in capsys.readouterr().err


def test_only_new_or_changed_images_are_uploaded(tmp_path):
    images = {}
    for name, color in [("same.png", "red"), ("edited.png", "red"), ("new.png", "red")]:
        images[name] = tmp_path / name
        Image.new("RGB", (8, 8), color).save(images[name])
    current = images["same.png"].read_bytes()
    edited_with_same_size = current[:-1] + b"?"

    published = {"same.png": current, "edited.png": edited_with_same_size}
    uploaded = []

    class FakeConfluence:
        def read_attachment(self, page_id, name):
            return published.get(name)

        def upload_attachment(self, page_id, file):
            uploaded.append(file.name)

    upload_images(FakeConfluence(), "1", Page("title", "body", images), dry_run=False)
    assert uploaded == ["edited.png", "new.png"]
