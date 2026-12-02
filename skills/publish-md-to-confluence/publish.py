"""Publish one Markdown file as a Confluence Cloud page.

md2cf only converts Markdown to storage format here; this module does the API
calls itself, for two reasons md2cf's CLI cannot cover:

- Images get a display width and are centred. md2cf sends them without a width,
  and Confluence's editor then pins each one at its pixel width on the next save,
  so a 1568px diagram overflows a 760px page.
- Attachments already on the page are reused and only new or resized files are
  uploaded. md2cf re-uploads every attachment on each run through an endpoint
  Confluence Cloud rejects with 415.

It does not know about Mermaid (render-mermaid.py runs first) or about the
credentials' origin: publish.sh loads `.env` into the environment.
"""

import argparse
import os
import re
import sys
from pathlib import Path

import requests
from md2cf.api import MinimalConfluence
from md2cf.document import get_page_data_from_file_path
from PIL import Image

# Confluence's default page body is 760px wide, so wider images are scaled to it.
MAX_WIDTH = 760
# A portrait screenshot at full body width runs several screens tall.
MAX_PORTRAIT_WIDTH = 400

IMAGE_TAG = re.compile(r'<ac:image([^>]*)>(\s*<ri:attachment ri:filename="([^"]+)")')
PAGE_ID_IN_URL = re.compile(r"/(?:pages|folder)/(\d+)")
SPACE_IN_URL = re.compile(r"/spaces/([^/]+)/")


def display_width(path: Path) -> int:
    """Return the width an image is shown at: its own, capped by orientation."""
    with Image.open(path) as image:
        width, height = image.size
    cap = MAX_PORTRAIT_WIDTH if height > width else MAX_WIDTH
    return min(width, cap)


def size_images(body: str, files: dict[str, Path]) -> str:
    """Give every attached image in the storage body a width and centre it."""

    def sized(match: re.Match) -> str:
        attrs, rest, name = match.groups()
        attrs = re.sub(r'\s+ac:(width|align|layout)="[^"]*"', "", attrs)
        width = display_width(files[name])
        return f'<ac:image ac:align="center" ac:layout="center" ac:width="{width}"{attrs}>{rest}'

    return IMAGE_TAG.sub(sized, body)


def resolve_parent(confluence: MinimalConfluence, parent: str | None, space: str) -> str | None:
    """Turn a page URL, a bare id or a title into a page id."""
    if not parent:
        return None
    if match := PAGE_ID_IN_URL.search(parent):
        return match.group(1)
    if parent.isdigit():
        return parent
    page = confluence.get_page(title=parent, space_key=space)
    if page is None:
        sys.exit(f"parent page not found: {parent!r} in space {space}")
    return page.id


def upload_attachments(
    confluence: MinimalConfluence, page, files: dict[str, Path], dry_run: bool
) -> None:
    """Upload files the page lacks, replace those whose size changed, skip the rest."""
    for name, path in files.items():
        existing = confluence.get_attachment(page, name) if page else None
        size = path.stat().st_size
        if existing and existing.extensions.fileSize == size:
            # shortcut: same size is treated as unchanged; an edit that keeps the byte count is missed.
            print(f"  keep    {name}")
            continue
        action = "replace" if existing else "upload"
        print(f"  {action:7} {name}")
        if dry_run:
            continue
        with path.open("rb") as handle:
            # PUT creates or updates by filename; Cloud answers POST .../{id}/data with 415.
            response = confluence.api.put(
                f"{confluence.host}content/{page.id}/child/attachment",
                headers={"X-Atlassian-Token": "nocheck"},
                files={"file": (name, handle)},
                data={"minorEdit": "true"},
            )
        response.raise_for_status()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", type=Path)
    parser.add_argument("parent", nargs="?", help="parent page URL, id or title")
    parser.add_argument("-s", "--space", help="default: the parent URL's space, then CONFLUENCE_SPACE")
    parser.add_argument("-t", "--title", help="page title (default: front matter, then H1)")
    parser.add_argument("--dry-run", action="store_true", help="show what would change")
    args = parser.parse_args()
    url_space = SPACE_IN_URL.search(args.parent or "")
    args.space = args.space or (url_space and url_space.group(1)) or os.environ.get("CONFLUENCE_SPACE")
    if not args.space:
        sys.exit("no space: pass --space or set CONFLUENCE_SPACE")

    document = get_page_data_from_file_path(args.file)
    title = args.title or document.title
    files = {Path(a).name: args.file.parent / a for a in document.attachments}
    body = size_images(document.body, files)

    confluence = MinimalConfluence(
        host=os.environ["CONFLUENCE_HOST"],
        username=os.environ["CONFLUENCE_USERNAME"],
        password=os.environ["CONFLUENCE_PASSWORD"],
    )
    parent_id = resolve_parent(confluence, args.parent, args.space)
    page = confluence.get_page(title=title, space_key=args.space, additional_expansions=["version"])

    print(f"{'update' if page else 'create'} {title!r} in {args.space}, parent {parent_id}")
    for name, path in files.items():
        print(f"  width   {name}: {display_width(path)}")
    if args.dry_run:
        upload_attachments(confluence, page, files, dry_run=True)
        return

    if page is None:
        page = confluence.create_page(args.space, title, body, parent_id=parent_id)
        upload_attachments(confluence, page, files, dry_run=False)
    else:
        upload_attachments(confluence, page, files, dry_run=False)
        page = confluence.update_page(page, body, parent_id=parent_id)
    print(f"done: {confluence.host.removesuffix('rest/api/')}{page._links.webui.lstrip('/')}")
    # shortcut: labels from front matter are not applied; add them when a doc needs labels.


if __name__ == "__main__":
    try:
        main()
    except requests.HTTPError as error:
        sys.exit(f"Confluence request failed: {error}")
