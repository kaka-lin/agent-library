---
name: publish-md-to-confluence
description: Publish or update a Markdown file as a Confluence Cloud page with md2cf, including Mermaid pre-rendering and repo-link rewriting. Use when asked to publish, push, upload, or sync a Markdown (.md) file to Confluence, or to turn a repo doc into a Confluence/wiki page.
---

# Publish Markdown to Confluence

Publish a Markdown file to a Confluence page with [`md2cf`](https://github.com/iamjackg/md2cf), run through `uvx` (no install). It converts Markdown to Confluence storage format and calls the REST API itself. Re-running the same command **updates the same page** (it matches by title), so it is also the sync path.

Not for Notion, Google Docs, or Confluence Server/Data Center with SSO-only auth (no API token).

## 1. Setup

- `uv` installed (provides `uvx`).
- Credentials in `<this-skill-dir>/.env`, copied from `.env.example`. `.env` is gitignored; never commit it.
- Confluence **Cloud** auth is basic auth: `CONFLUENCE_USERNAME` is the account email and `CONFLUENCE_PASSWORD` an [API token](https://id.atlassian.com/manage-profile/security/api-tokens) — the names `md2cf` itself reads. Do NOT use `--token` or `CONFLUENCE_TOKEN` — that is the Server/DC bearer token and returns 401 on Cloud.
- `CONFLUENCE_HOST` is the REST API base and must end with `/wiki/rest/api` (`https://<site>.atlassian.net/wiki/rest/api`); otherwise `space/<KEY>` returns 404.
- **Never put the API token on the command line**; it leaks to shell history. Keep it in `.env`, or leave `CONFLUENCE_PASSWORD` empty and let `md2cf` prompt for it.

## 2. Prepare the File

Do these before the first dry-run. Each step writes a prepared copy; never edit the source document.

- **Page title.** `md2cf` reads only two front matter keys, `title` and `labels`, and strips front matter before upload. Put the title there:

    ```yaml
    ---
    title: Threads API Integration Plan
    ---
    ```

    Without `title:`, the top-level heading is used; override with `-- -t "Some Title"`. Changing the title later creates a second page instead of renaming the first — rename in Confluence, or update by id with `-- -i <page-id>`.

- **Relative repo links become dead links.** Rewrite `](../path)` to the repository's web URL, taken from `git remote get-url origin` (converted to its https form) plus `/-/blob/<branch>/` on GitLab or `/blob/<branch>/` on GitHub. Adjust the `../` depth to the doc's location:

    ```bash
    sed 's#](\.\./#](<repo-web-url>/-/blob/main/#g' docs/ARCHITECTURE.md > /tmp/ARCHITECTURE.md
    ```

- **Mermaid renders as source, not diagrams.** If Confluence has no Mermaid app, pre-render each ` ```mermaid ` block to a PNG with the bundled helper (needs `npx`); `md2cf` uploads the PNGs as attachments. Run it last, on the output of the link rewrite if there was one:

    ```bash
    python <this-skill-dir>/render-mermaid.py /tmp/ARCHITECTURE.md /tmp/out
    ```

Publish the last prepared copy (here `/tmp/out/ARCHITECTURE.md`), or the source itself when no step applied.

## 3. Publish

Use the bundled `publish.sh`. It loads `.env`, accepts the parent as a **page URL, a page id, or a parent title**, and passes anything after `--` to `md2cf`:

```bash
<this-skill-dir>/publish.sh <file.md> [parent] [-- extra md2cf args]
```

1. **Dry-run first.** It uploads nothing but still needs valid host, space and credentials. Check its output for links the rewrite missed:

    ```bash
    ./publish.sh /tmp/out/ARCHITECTURE.md <parent-page-id> -- --dry-run
    ```

2. **Publish or update.** Paste the parent page's URL as-is; the id is parsed from its `/pages/<id>/` segment. Omit the parent to publish at the top level of the space:

    ```bash
    ./publish.sh /tmp/out/ARCHITECTURE.md https://<site>.atlassian.net/wiki/spaces/<SPACE>/pages/<page-id>/<Title>
    ```

3. **Re-sync after edits**: repeat the preparation, then the same command; add `-- --only-changed` to skip unchanged pages.
