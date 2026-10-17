---
name: markdown-code-style
description: Markdown authoring style — structure, spacing, lists, and formatting conventions
trigger: model_decision
paths:
  - "**/*.md"
---

# Markdown Code Style & Conventions

**Apply when:** writing, editing, or formatting Markdown (`.md`) files.

This style guide draws on the [markdownlint](https://github.com/DavidAnson/markdownlint) rule set, with a global preference for 2-space indentation and explicit blank lines around code blocks. No linter is run: check a file against this guide rule by rule, since a linter misses the rules that matter most here (wrapping style, list density, enumerations).

## 1. Line Wrapping

Wrapping prose is optional, but keep one style within a file — either hard-wrap every paragraph or none.

## 2. Spacing and Alignment

### 2.1 Indentation

Never use tabs. Use spaces for indentation, with the width determined by list type:

- **Unordered lists (`-`):** Use **2 spaces**. The marker `-` is 2 characters wide, so 2 spaces aligns continuation content with the item text.
- **Ordered lists (`1.`):** Use **4 spaces**. The marker `1.` is 3 characters wide; 4 spaces is the safe convention that works across all CommonMark/GFM parsers.

This rule applies to:

- Nested lists (ordered and unordered)
- Continuation content (paragraphs, code blocks) inside list items

**Correct (unordered — 2 spaces):**

```markdown
- Item 1
  - Sub-item A
  - Sub-item B
    - Deep sub-item
```

**Correct (ordered — 4 spaces):**

```markdown
1. First item
    - Sub-item A
    - Sub-item B
2. Second item
```

**Incorrect (2 spaces in ordered list):**

```markdown
1. First item
  - Sub-item A
```

### 2.2 Blank Lines

Structure the document visually using blank lines, leaving exactly one empty line where needed.

- Leave one blank line before and after headers (`H1`-`H6`).
- Leave one blank line before and after lists.
- **Critical:** Always leave a blank line between a regular paragraph and a list.
- Leave one blank line before and after code blocks and blockquotes.
- **Critical (Nested):** Even when a code block is nested inside a list item, it must have a blank line before it to ensure correct parsing and visibility.

**Correct:**

````markdown
Group imports in three blocks, separated by blank lines, in this order:

1. Standard library
2. Third-party packages
3. Local / project imports
````

**Incorrect:**

````markdown
Group imports in three blocks, separated by blank lines, in this order:
1. Standard library
2. Third-party packages
3. Local / project imports
````

**Correct (Nested):**

````markdown
- Item 1

  ```bash
  code
  ```

- Item 2
````

## 3. Headings

### 3.1 Basics

- Use one `H1` per document and never skip levels (for example, `H1` straight to `H3`).
- Leave exactly one space between the `#` characters and the heading text.
- Do not use horizontal rules (`---` or `***`) to divide sections. Rely on headings and blank lines for visual separation.

### 3.2 Semantic Headings vs. Pseudo-headers

Do not use bold text alone to simulate a section header (pseudo-headers). Always use the appropriate heading level (`#`, `##`, `###`) to define the document structure. This ensures that tools (like Table of Contents generators) and readers can correctly navigate the document.

**Correct (Semantic):**

```markdown
### 撰寫原則

- 規則 1
- 規則 2
```

**Incorrect (Pseudo-header):**

```markdown
**撰寫原則：**

- 規則 1
- 規則 2
```

## 4. Lists

### 4.1 Basics

- Use `-` as the only unordered-list marker. Do not mix `*`, `+`, and `-`.
- Leave exactly one space between the list marker (`-` or `1.`) and the item text.

### 4.2 Ordered Lists

Use a consistent ordered-list style throughout the document. When the numbering itself matters, write the actual sequence. When the numbering is only structural, you may use `1.` for every item.

**Recommended:**

```markdown
1. First step
2. Second step
3. Third step
```

### 4.3 Hierarchical Nesting

When organizing complex steps (e.g., in a workflow), use hierarchical nesting to group sub-tasks, commands, and details logically. Indent as in [Indentation](#21-indentation): 4 spaces under ordered items, 2 spaces under `-` items, relative to the marker.

**Correct Hierarchical Structure:**

````markdown
1. Step title

    General description of the step.

    - Sub-task topic

      Sub-task specific description.

      ```bash
      # Command belongs to this sub-task
      command
      ```

      - Detail 1 about the sub-task
      - Detail 2 about the sub-task

    - Next sub-task

      Its description.
````

### 4.4 List Density (Tight vs. Loose)

Choose list density based on the complexity and purpose of the content.

- **Tight lists (preferred for simple steps):** Do not leave blank lines between items. Use these for short bullet points or sequential operational steps.
- **Loose lists (for nested blocks and complex explanations):** Leave one blank line between all items. CommonMark makes a list loose as soon as any item contains a blank line, which a nested code block requires (see [Blank Lines](#22-blank-lines)), so any list whose items contain nested blocks is loose.

**Correct (Loose — an item contains a nested block):**

````markdown
1. First step.

2. Second step with sub-tasks:

    - Sub-task A:

      ```bash
      cmd
      ```

3. Third step.
````

**Correct (Loose List for Detailed Info):**

```markdown
- **遇到的問題**：前端 UI 與後端 API 被瀏覽器阻擋。

- **解決方案**：腳本透過函式動態設定白名單。

- **手動設定**：直接在 `.env` 中設定 `ALLOWED_ORIGINS`。
```

### 4.5 Enumerations Become Lists

When a sentence names three or more parallel items — each with its own value, path or detail — write them as a list, one item per line, not as a comma-separated run. A short, plain enumeration with no per-item detail ("Python, Go and Rust") stays inline. If a sentence runs past three lines and contains such an enumeration, it is a list that has not been formatted yet.

**Correct:**

```markdown
Each agent reads its own global rules directory:

- Claude Code: `~/.claude/rules/`
- Codex: `~/.codex/rules/`
- Antigravity: `~/.gemini/config/rules/`
```

**Incorrect:**

```markdown
Each agent reads its own global rules directory — Claude Code `~/.claude/rules/`, Codex `~/.codex/rules/`, Antigravity `~/.gemini/config/rules/`.
```

## 5. Code Blocks and Inline Elements

### 5.1 Fenced Code Blocks

Always use fenced code blocks (` ``` `) instead of indented code blocks so syntax highlighting works correctly. Always specify the language identifier.

**Correct:**

```python
def hello_world():
    print("Hello, world!")
```

**Correct (Nested):**

````markdown
1. First step

    ```python
    print("Indented content")
    ```

2. Second step
````

**Incorrect (no language tag, then an indented code block):**

````markdown
```
def hello_world():
    print("Hello, world!")
```

    def hello_world():
        print("Hello, world!")
````

### 5.2 Inline Code

Use single backticks for inline code, variables, file names, and commands mentioned in prose.

## 6. Links and Images

### 6.1 Reference vs. Inline Links

For links that appear multiple times, prefer reference links placed at the bottom of the document. For one-off links, use inline links.

**Inline Link:**

```markdown
Read the [official documentation](https://example.com/docs).
```

**Reference Link:**

```markdown
Read the [official documentation][docs].

[docs]: https://example.com/docs "Optional Title"
```

### 6.2 Images

Always provide descriptive alt text for accessibility.

**Example:**

````markdown
![Architecture diagram showing the data flow from API to Database](./assets/architecture.png)
````

### 6.3 Section Cross-References

Reference another section with an **anchor link** to its heading — never with a section sign (`§`) or a hardcoded section number. Renderers auto-generate an anchor id from each heading (lowercased, spaces become `-`, most punctuation stripped; non-ASCII letters such as CJK are preserved), so `## 3. Data Model` is reachable at `#3-data-model`. Across files, use `[text](other.md#anchor)`.

Anchor links are clickable and survive reordering and edits elsewhere in the document. Renaming or renumbering the target heading changes its anchor (`## 4. Data Model` becomes `#4-data-model`), so update the links when you do that. When merely describing a document's own structure, name the sections in prose instead of numbering them — literal numbers rot when sections are reordered.

**Correct:**

````markdown
See the [data model](#3-data-model) for the schema.
The first half covers setup; the second half covers the data model.
````

**Incorrect:**

````markdown
See §3 for the schema.
See section 3 for the schema.
````

## 7. Emphasis

Use `**` for bold and one of `_` or `*` for italic consistently within a document, and only when it adds meaning.

## 8. Language and Tone

Write clearly and directly: active voice, consistent terminology and naming, parallel structure in lists and headings.

## 9. Summary

Follow these core rules in every Markdown file:

- Use 2 spaces for unordered list indentation, 4 spaces for ordered lists.
- Leave blank lines around headings, lists, code blocks, and blockquotes.
- Always add a blank line before a nested code block inside a list item.
- Use fenced code blocks with language identifiers.
- Keep heading levels in order.
- Use `-` for unordered lists.
- Write three or more parallel items with their own details as a list, not a comma-separated sentence.
- Keep ordered-list formatting consistent.
- Prefer semantic structure (H1-H6) over visual tricks (e.g., bolded pseudo-headers).
