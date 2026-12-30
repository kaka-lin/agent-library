"""HTTP client for one Confluence Cloud site.

Finds and saves pages and uploads their images. It uses the v2 API, except for
uploads, which v2 has no endpoint for. It knows nothing about Markdown or what a
page says.
"""

from pathlib import Path
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3 import Retry


class ConfluenceError(Exception):
    """Confluence refused a request, or something it was asked for does not exist."""


class Confluence:
    """A signed-in session on one site."""

    def __init__(self, host: str, username: str, password: str) -> None:
        """`host` is the site's REST base, ending in /wiki/rest/api."""
        self.site = host.split("/rest/api")[0]
        self._session = requests.Session()
        self._session.auth = (username, password)
        self._session.mount("https://", HTTPAdapter(max_retries=Retry(4, backoff_factor=1)))

    def get_space_id(self, key: str) -> str:
        """The id of the space with this key."""
        spaces = self._request("GET", "/api/v2/spaces", params={"keys": key})["results"]
        if not spaces:
            raise ConfluenceError(f"space not found: {key!r}")
        return spaces[0]["id"]

    def find_page(self, space_id: str, title: str) -> dict[str, Any] | None:
        """The current page with exactly this title, or None."""
        query = {"space-id": space_id, "title": title, "status": "current"}
        pages = self._request("GET", "/api/v2/pages", params=query)["results"]
        return pages[0] if pages else None

    def create_page(
        self, space_id: str, title: str, body: str, parent_id: str | None
    ) -> dict[str, Any]:
        """Create a page; without a parent it goes to the top of the space."""
        content = _page_content(title, body, parent_id) | {"spaceId": space_id}
        return self._request("POST", "/api/v2/pages", json=content)

    def update_page(self, page: dict[str, Any], body: str, parent_id: str | None) -> dict[str, Any]:
        """Replace a page's body; without a parent it stays where it is."""
        content = _page_content(page["title"], body, parent_id) | {
            "id": page["id"],
            "version": {"number": page["version"]["number"] + 1},
        }
        return self._request("PUT", f"/api/v2/pages/{page['id']}", json=content)

    def read_attachment(self, page_id: str, name: str) -> bytes | None:
        """The content of a page's attachment, or None when it has no such file."""
        path = f"/api/v2/pages/{page_id}/attachments"
        found = self._request("GET", path, params={"filename": name})["results"]
        return self._send("GET", found[0]["downloadLink"]).content if found else None

    def upload_attachment(self, page_id: str, file: Path) -> None:
        """Add a file to a page, or replace the one with the same name."""
        with file.open("rb") as handle:
            self._request(
                "PUT",
                f"/rest/api/content/{page_id}/child/attachment",
                headers={"X-Atlassian-Token": "nocheck"},
                files={"file": (file.name, handle)},
                data={"minorEdit": "true"},
            )

    def _request(self, method: str, path: str, **options: Any) -> dict[str, Any]:
        return self._send(method, path, **options).json()

    def _send(self, method: str, path: str, **options: Any) -> requests.Response:
        response = self._session.request(method, self.site + path, timeout=60, **options)
        if not response.ok:
            raise ConfluenceError(
                f"{method} {path} failed with {response.status_code}: {response.text[:500]}"
            )
        return response


def _page_content(title: str, body: str, parent_id: str | None) -> dict[str, Any]:
    content = {
        "status": "current",
        "title": title,
        "body": {"representation": "storage", "value": body},
    }
    return content | {"parentId": parent_id} if parent_id else content
