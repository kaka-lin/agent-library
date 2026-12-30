# /// script
# requires-python = ">=3.10"
# dependencies = ["md2cf", "pillow", "requests"]
# ///
"""Publish one Markdown file as a Confluence page, or update the page with its title.

Run it through publish.sh, which supplies the credentials.
"""

import argparse
import os
import re
import subprocess
import sys
from datetime import date
from functools import cache
from pathlib import Path
from urllib.parse import quote, unquote

from confluence import Confluence, ConfluenceError
from convert import (
    ImageError,
    Page,
    convert,
    display_width,
    find_anchor,
    read_title,
    replace_links,
)


def git(folder: Path, *arguments: str) -> str:
    """The output of a git command run in a folder, empty when it fails."""
    command = ["git", "-C", folder, *arguments]
    return subprocess.run(command, capture_output=True, text=True, check=False).stdout.strip()


def find_changed_date(file: Path) -> str | None:
    """The day a file last changed: today if uncommitted, else its last commit.

    None when the file is not in a git repository.
    """
    file = file.resolve()
    if git(file.parent, "status", "--porcelain", "--", file.name):
        return date.today().isoformat()
    return git(file.parent, "log", "-1", "--format=%cs", "--", file.name) or None


def find_repository_url(path: Path) -> str | None:
    """The web page of a file or folder on its remote's default branch, None without a remote."""
    folder = path if path.is_dir() else path.parent
    remote = git(folder, "remote", "get-url", "origin")
    # git@host:group/repo.git, ssh://git@host/group/repo.git or https://user@host/group/repo.git
    match = re.fullmatch(r"(?:\w+://)?(?:[^@/]+@)?([^:/]+)(?::\d+)?[:/](.+?)(?:\.git)?/?", remote)
    if not match:
        return None
    host, repository = match.groups()
    head = git(folder, "symbolic-ref", "--short", "refs/remotes/origin/HEAD") or "origin/main"
    relative = path.relative_to(git(folder, "rev-parse", "--show-toplevel")).as_posix()
    if not git(folder, "ls-tree", head, "--", path if path != folder else "."):
        print(f"  warning: not on {head} yet, so its link is dead: {relative}", file=sys.stderr)
    separator = "" if host == "github.com" else "/-"
    kind = "tree" if path.is_dir() else "blob"
    branch = head.removeprefix("origin/")
    return f"https://{host}/{repository}{separator}/{kind}/{branch}/{quote(relative)}"


def link_files(confluence: Confluence, space_id: str, source: Path, body: str) -> str:
    """Point relative links at the linked document's page, else at the file in its repository."""

    @cache
    def find_url(link: str) -> str:
        path, _, slug = link.partition("#")
        if not path or path.startswith("/") or re.match(r"[a-z][a-z0-9+.-]*:", path, re.IGNORECASE):
            return link
        target = (source.resolve().parent / unquote(path)).resolve()
        if not target.exists():
            print(f"  warning: no file for link {link}", file=sys.stderr)
            return link

        page = target.suffix == ".md" and confluence.find_page(space_id, read_title(target))
        if page:
            url = confluence.site + page["_links"]["webui"]
            slug = slug and find_anchor(target, slug)
        else:
            url = find_repository_url(target)
        if not url:
            print(f"  warning: no web page for link {link}", file=sys.stderr)
            return link
        url = f"{url}#{slug}" if slug else url
        print(f"  link    {link} -> {url}")
        return url

    return replace_links(body, find_url)


def find_parent_id(confluence: Confluence, space_id: str, parent: str) -> str:
    """The id behind a page or folder URL, a bare id, or a page title."""
    if match := re.search(r"/(?:pages|folder)/(\d+)", parent):
        return match.group(1)
    if parent.isdigit():
        return parent
    page = confluence.find_page(space_id, parent)
    if page is None:
        raise ConfluenceError(f"parent page not found: {parent!r}")
    return page["id"]


def upload_images(confluence: Confluence, page_id: str | None, page: Page, dry_run: bool) -> None:
    """Upload the images a page lacks or whose content changed."""
    for name, file in page.images.items():
        published = confluence.read_attachment(page_id, name) if page_id else None
        is_current = published == file.read_bytes()
        action = "keep" if is_current else "upload" if published is None else "replace"
        print(f"  {action:7} {name}, shown {display_width(file)}px wide")
        if not dry_run and not is_current:
            confluence.upload_attachment(page_id, file)


def parse_arguments() -> argparse.Namespace:
    """Read the command line; the space falls back to the parent URL's, then the default."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", type=Path)
    parser.add_argument("parent", nargs="?", help="parent page or folder: URL, id or page title")
    parser.add_argument("-s", "--space", help="space key")
    parser.add_argument("-t", "--title", help="page title (default: front matter, then H1)")
    parser.add_argument(
        "--source",
        type=Path,
        help="original of a prepared copy, to date it and find the files it links to",
    )
    parser.add_argument("--dry-run", action="store_true", help="show what would change")
    arguments = parser.parse_args()
    if not arguments.space:
        url_space = re.search(r"/spaces/([^/]+)/", arguments.parent or "")
        arguments.space = url_space.group(1) if url_space else os.environ.get("CONFLUENCE_SPACE")
    if not arguments.space:
        parser.error("no space: pass --space or set CONFLUENCE_SPACE")
    return arguments


def main() -> None:
    """Convert the file, then create or update its page."""
    arguments = parse_arguments()
    source = arguments.source or arguments.file
    changed = find_changed_date(source)
    if changed is None:
        print("  warning: not in git, so no updated date; pass --source", file=sys.stderr)
    page = convert(arguments.file, arguments.title, changed)

    confluence = Confluence(
        os.environ["CONFLUENCE_HOST"],
        os.environ["CONFLUENCE_USERNAME"],
        os.environ["CONFLUENCE_PASSWORD"],
    )
    space_id = confluence.get_space_id(arguments.space)
    parent_id = arguments.parent and find_parent_id(confluence, space_id, arguments.parent)
    published = confluence.find_page(space_id, page.title)
    print(f"{'update' if published else 'create'} {page.title!r} in {arguments.space}")
    print(f"  parent {parent_id}, changed {changed}")
    page.body = link_files(confluence, space_id, source, page.body)

    if arguments.dry_run:
        upload_images(confluence, published and published["id"], page, dry_run=True)
        return
    if published:
        # Images go first, so the new body never points at one that is missing.
        upload_images(confluence, published["id"], page, dry_run=False)
        published = confluence.update_page(published, page.body, parent_id)
    else:
        published = confluence.create_page(space_id, page.title, page.body, parent_id)
        upload_images(confluence, published["id"], page, dry_run=False)
    print(f"done: {confluence.site}{published['_links']['webui']}")


if __name__ == "__main__":
    try:
        main()
    except (ConfluenceError, ImageError) as error:
        sys.exit(str(error))
