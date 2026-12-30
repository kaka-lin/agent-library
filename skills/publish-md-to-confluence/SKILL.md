---
name: publish-md-to-confluence
description: Publish or update a Markdown file as a Confluence Cloud page with md2cf, including Mermaid pre-rendering and repo-link rewriting. Use when asked to publish, push, upload, or sync a Markdown (.md) file to Confluence, or to turn a repo doc into a Confluence/wiki page.
---

# Publish Markdown to Confluence

`scripts/publish.sh` publishes one Markdown file as a Confluence Cloud page. Running it again **updates the same page**, matched by title, so it is also how a page is kept in sync. The Markdown is never changed.

Not for Notion, Google Docs, or Confluence Server/Data Center.

## What the Page Gets

Every document:

- **An updated date** under the title, `更新日期：` or `Last updated:` by the document's main language: the file's last commit date, or today when it has uncommitted changes. A document whose opening already states one keeps its own.
- **No repeated title.** An opening H1 identical to the page title is left out, because Confluence shows the title itself.
- **Working in-page links.** `[text](#anchor)` is pointed at Confluence's anchor for the heading. A link with no matching heading is left alone and printed as a warning.
- **Working file links.** A relative link to a `.md` file whose title matches a page in the space opens that page; any other goes to the file in its GitLab or GitHub repository. Each is printed, with a warning for a file that is missing or not on the default branch yet.
- **A table of contents** where the file has a `[[_TOC_]]` line, three levels deep.
- **Coloured panels** for GitHub alerts such as `> [!NOTE]`. Plain quotes stay quotes.
- **Expand sections** for `<details>` blocks, titled by their `<summary>`.
- **Sized images**, centred, at most 760px wide, or 400px for a portrait one. An image is uploaded only when the page lacks it or its content changed.
- **Tables as wide as the text**, all the same width, with columns sized by their content. A row that fills only its first cell becomes a group heading.
- **Joined paragraphs.** Confluence would show each hard-wrapped line as a line break. Chinese lines are joined without a space.

API documents, recognised by an endpoint such as `` `GET /api/users` `` on its own in a third-level heading, line or table cell, also get:

- **Coloured method badges** on those endpoints.
- **A table of contents of two levels**, so it does not list every endpoint.

## 1. Setup

- Install `uv`.
- Copy `.env.example` to `.env` in this folder and fill it in; its comments explain each value. Never commit or print `.env`, and never put the API token on the command line.

## 2. Prepare the File

Skip what does not apply. Each step writes a copy; never edit the source document.

- **Title.** It comes from `-t`, else front matter `title:`, else the H1. A new title creates a second page, so to rename one, rename it in Confluence first.

- **Images** must be written `![alt](path)`; the file behind an HTML `<img>` is not uploaded. Publishing stops at two images with the same file name. A copy needs its images beside it at the same relative paths.

- **SVG** is not shown by Confluence, so publishing stops at one. Put a PNG beside the copy, never in the repository, and point the copy's link at it. A diagram-design image is exported from its `.html` source, in that skill's folder:

    ```bash
    python3 scripts/export_png.py <repo>/docs/<folder>/images/<name>-flow.html <copy folder>/images/<name>-flow.png
    ```

    This needs Python's Playwright and its Chromium; activate the environment that has them. Without them, use `rsvg-convert -z 2 <svg> -o <png>`, whose fonts may differ. With neither, show diagram-design's install instructions and stop; never install them yourself.

- **Mermaid** shows as source unless the site has a Mermaid app. Draw the blocks as PNGs, last, on the output of the other steps (needs `npx`):

    ```bash
    python3 <this-skill-dir>/scripts/render-mermaid.py /tmp/ARCHITECTURE.md /tmp/out
    ```

    If it reports `Could not find chrome-headless-shell`, set `PUPPETEER_EXECUTABLE_PATH` to an installed Chrome.

- **Other Confluence macros** go inside a `<div>`; a bare one shows as raw XML.

## 3. Publish

```bash
<this-skill-dir>/scripts/publish.sh <file.md> [parent] [-s SPACE] [-t "Title"] [--source <original.md>] [--dry-run]
```

- **`parent`**: a page or folder URL, its id, or a page title. Without it, a new page goes to the top of the space and an existing one stays where it is.
- **`-s`**: defaults to the space in the parent URL, then `CONFLUENCE_SPACE`. Pass it when the parent is an id or title in another space.
- **`--source`**: the repository file behind a prepared copy. The copy is not in git, so without this the page gets no updated date, its file links stay dead, and warnings are printed.

1. **Dry-run first** with `--dry-run`. It writes nothing, and prints whether the page will be created or updated and what happens to each link and image.
2. **Before an update, check the page history for other editors.** The body is replaced, so edits made in Confluence are lost: if someone else has edited it, stop and ask the user.
3. **Publish**, then open the page, or read it back through the API, and check that the images and tables are there.

After changing the scripts, run the tests as the first lines of `scripts/test_publish.py` say.
