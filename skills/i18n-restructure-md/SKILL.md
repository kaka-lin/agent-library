---
name: i18n-restructure-md
description: Restructure a repository's Markdown documentation into a bilingual hierarchy (docs/en/ and docs/zh-TW/) with a language toggle, synced links and Taiwan terminology. Use when asked to internationalize docs, add bilingual support, or split docs into en/ and zh-TW/.
---

# i18n Markdown Restructuring

## Steps

### 1. Map the Documents

- Scan the root directory and `docs/` for all `.md` files.
- Determine the documentation's current primary language.
- Plan the mirrored structure under `docs/en/` and `docs/zh-TW/`.

### 2. Translate into Both Folders

For every document, create an English version in `docs/en/` and a Traditional Chinese version in `docs/zh-TW/`, at the same relative path. Apply this Taiwan terminology:

| English | zh-TW |
| --- | --- |
| Clone | Clone（不翻譯） |
| Repository | Repository（不翻譯） |
| Memory | 記憶體 |
| Data / Database | 資料 / 資料庫 |
| Object Storage | 物件儲存 (Object Storage) |
| Project | 專案 |
| Disk | 磁碟 |

### 3. Add the Language Toggle

Directly below the H1 of **every** Markdown file:

```markdown
# [Title]

[English](relative/path/to/en/file.md) | [繁體中文](relative/path/to/zh-TW/file.md)
```

Compute each relative path from the file's own location so the toggle works across folders.

### 4. Sync Links

- Internal links point to the new location inside the same language folder: a link from `setup.md` to `deep-dive.md` stays `deep-dive.md` within `en/`.
- The root `README.md` is English and links to the `docs/en/` and `docs/zh-TW/` landing pages; `README.zh-TW.md` is the secondary portal.

### 5. Final Check

- [ ] Terminology: no 「克隆」, 「內存」 or 「儲存庫」.
- [ ] Every toggle and internal link resolves.
- [ ] Every source document exists in both language folders.
