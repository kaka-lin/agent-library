---
name: publish-md-to-confluence
description: Publish or update a Markdown file as a Confluence Cloud page with md2cf, including Mermaid pre-rendering and repo-link rewriting. Use when asked to publish, push, upload, or sync a Markdown (.md) file to Confluence, or to turn a repo doc into a Confluence/wiki page.
---

# Publish Markdown to Confluence

Publish a Markdown file to a Confluence page. [`md2cf`](https://github.com/iamjackg/md2cf) converts the Markdown to Confluence storage format; the bundled `publish.py`, run through `uv` (no install), then calls the REST API. Re-running the same command **updates the same page** (it matches by title), so it is also the sync path.

What `publish.py` adds over the `md2cf` CLI:

- **Images get a size.** Each image is centred and shown at its own width, capped at 760px (Confluence's page body) or 400px for a portrait image. Without a width, Confluence's editor pins every image at its pixel width on the next save and wide ones overflow the page.
- **Attachments are reused.** Only files the page lacks, or whose size changed, are uploaded. The `md2cf` CLI re-uploads every attachment through an endpoint Confluence Cloud rejects with 415, so its updates fail.

Not for Notion, Google Docs, or Confluence Server/Data Center with SSO-only auth (no API token).

## 1. Setup

- `uv` installed (provides `uvx`).
- Credentials in `<this-skill-dir>/.env`, copied from `.env.example`. `.env` is gitignored; never commit it.
- Confluence **Cloud** auth is basic auth: `CONFLUENCE_USERNAME` is the account email and `CONFLUENCE_PASSWORD` an [API token](https://id.atlassian.com/manage-profile/security/api-tokens) — the names `publish.py` reads. Do NOT use `--token` or `CONFLUENCE_TOKEN` — that is the Server/DC bearer token and returns 401 on Cloud.
- `CONFLUENCE_HOST` is the REST API base and must end with `/wiki/rest/api` (`https://<site>.atlassian.net/wiki/rest/api`); otherwise `space/<KEY>` returns 404.
- **Never put the API token on the command line**; it leaks to shell history. Keep it in `.env`.

## 2. Prepare the File

Do these before the first dry-run. Each step writes a prepared copy; never edit the source document.

- **Page title.** `md2cf` reads only two front matter keys, `title` and `labels`, and strips front matter before upload. Put the title there:

    ```yaml
    ---
    title: Threads API Integration Plan
    ---
    ```

    Without `title:`, the top-level heading is used; override with `-t "Some Title"`. Changing the title later creates a second page instead of renaming the first — rename the page in Confluence first. Front matter `labels` are not applied.

- **Relative repo links become dead links.** Rewrite `](../path)` to the repository's web URL, taken from `git remote get-url origin` (converted to its https form) plus `/-/blob/<branch>/` on GitLab or `/blob/<branch>/` on GitHub. Adjust the `../` depth to the doc's location:

    ```bash
    sed 's#](\.\./#](<repo-web-url>/-/blob/main/#g' docs/ARCHITECTURE.md > /tmp/ARCHITECTURE.md
    ```

- **Confluence macros go in a `<div>`.** A table of contents, for example, survives every re-publish when it sits in the Markdown right under the H1. Without the `<div>`, `md2cf` escapes the tag and the page shows raw XML; GitHub and VS Code hide it:

    ```html
    <div><ac:structured-macro ac:name="toc" ac:schema-version="1"><ac:parameter ac:name="maxLevel">3</ac:parameter></ac:structured-macro></div>
    ```

    Write images as `![alt](path)`, never as HTML `<img>`: `md2cf` passes `<img>` through untouched, so the file is not uploaded and the image breaks.

- **Mermaid renders as source, not diagrams.** If Confluence has no Mermaid app, pre-render each ` ```mermaid ` block to a PNG with the bundled helper (needs `npx`); `publish.py` uploads the PNGs as attachments. Run it last, on the output of the link rewrite if there was one:

    ```bash
    python <this-skill-dir>/render-mermaid.py /tmp/ARCHITECTURE.md /tmp/out
    ```

Publish the last prepared copy (here `/tmp/out/ARCHITECTURE.md`), or the source itself when no step applied.

## 3. Publish

Use the bundled `publish.sh`. It loads `.env` and runs `publish.py`, which accepts the parent as a **page URL, a page id, a folder id, or a parent title**:

```bash
<this-skill-dir>/publish.sh <file.md> [parent] [-s SPACE] [-t "Title"] [--dry-run]
```

The space comes from `-s`, else from the parent URL's `/spaces/<KEY>/`, else from `CONFLUENCE_SPACE`. Pass `-s` when the parent is a bare id or title in another space.

1. **Dry-run first.** It writes nothing but still needs valid host, space and credentials. It prints whether the page will be created or updated, each image's width, and which attachments it would upload, replace or keep:

    ```bash
    ./publish.sh /tmp/out/ARCHITECTURE.md <parent-page-id> --dry-run
    ```

2. **Publish or update.** Paste the parent page's URL as-is; the id is parsed from its `/pages/<id>/` segment. Omit the parent to publish at the top level of the space:

    ```bash
    ./publish.sh /tmp/out/ARCHITECTURE.md https://<site>.atlassian.net/wiki/spaces/<SPACE>/pages/<page-id>/<Title>
    ```

3. **Re-sync after edits**: repeat the preparation, then the same command. The page body is replaced, so edits made in Confluence are lost unless they are in the Markdown; check the page history for other editors first.
