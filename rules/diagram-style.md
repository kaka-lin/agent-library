---
name: diagram-style
description: "Flow diagrams in documents (tech reports, proposals, architecture docs): what every diagram must show, which tool draws it, diagram-design and Mermaid conventions, file names, export and embedding"
trigger: model_decision
paths:
  - "**/*-flow.html"
  - "**/*-flow.svg"
---

# Diagram Style & Conventions

A flow diagram in a document is read by someone deciding whether the process is
right: a manager judging what it costs, a reviewer checking where a person has
to step in, an engineer about to change one step. They look at the diagram
before they read a word, so it has to stand on its own.

**Apply when:** drawing a flow diagram for a document — a technical report, a
proposal, an `ARCHITECTURE.md` — or exporting and embedding one.

The document's own rule or skill says which diagrams it needs; this file says
how every one of them is drawn.

## 1. What Every Diagram Shows

- **Steps that wait for a person stand out**: the run stops until someone
  confirms, approves or replies.
- **Steps that cost money stand out**: the step calls a paid external service,
  such as image, voice or video generation.
- **Plain words**: the same words the document uses, never a function name the
  reader has not met.
- **One diagram per independent line.** When the process splits into lines
  that never meet, draw each as its own diagram under its own heading; one
  diagram holding both makes the reader work out which arrows belong together.

## 2. Which Tool

Use diagram-design in every document, so they all look alike. Only an agent
without it draws in [Mermaid](#4-mermaid). An agent has it when it appears in
its skill list.

## 3. diagram-design

Follow its own `SKILL.md` to choose the diagram type, draw, and run its checks.
An overall architecture suits Architecture or Data flow; a single process suits
Flowchart, Process or Swimlane. Leave colours and layout to its defaults.

- **Mark with tags, not colour.** Put a tag on the box: 「等人」 and 「付費」 in a
  Chinese document, `Waits` and `Paid` in an English one. diagram-design allows
  its accent colour on at most two elements, too few to spend on marks.
- **Skip its legend strip**, which its checklist asks for, along with the extra
  `viewBox` height it reserves: the tags explain themselves. A note the reader
  needs, such as "paid marks only external services; each step also has the
  agent's own model cost", goes in one sentence under the image, where it is
  searchable and translated with the text.
- **Do not stop at its three pauses.** Invoking the document's skill already
  answered them:
  - first use asks whether to customise the style: keep the default and skip
    onboarding;
  - it asks to confirm the plan before drawing: draw, and put the plan in the
    final report to the user;
  - it does not export on its own: export as below.
- **File names end in `-flow`**, in English kebab-case, so they never collide
  with screenshots in the same folder: `images/<name>-flow.html`. The `.html`
  is the source and stays in the repository beside the export.
- **Export SVG only.** It needs nothing but `python3`:

  ```bash
  # Run in diagram-design's skill folder, where its SKILL.md is
  python3 scripts/export_svg.py <repo>/docs/<folder>/images/<name>-flow.html
  ```

  Claude Code can run `/diagram-design:export-diagram <html file> --svg-only`
  instead. A PNG is made only to publish to Confluence, as
  `publish-md-to-confluence` says, and never enters the repository.

- **Embed the SVG** with alt text that says what the diagram shows:
  `![Order flow: checkout to delivery](images/order-flow.svg)`.
- **Look at it.** Open the rendered diagram before reporting it done, and say so
  in the report when it could not be viewed.

## 4. Mermaid

Use a ` ```mermaid ` block in the Markdown itself; there is no `.html` or
`.svg`.

**Mark waits and costs with these two classes.** Copy them verbatim so every
document marks steps the same way, and put a one-line key under the diagram in
the document's language:

```mermaid
flowchart TB
  classDef wait fill:#fde68a,stroke:#b45309,color:#1f2937
  classDef paid fill:#bfdbfe,stroke:#1d4ed8,color:#1f2937
  confirm[Confirm the draft]:::wait
  voice[Voice the script]:::paid
```

```markdown
Yellow: waits for a person. Blue: calls a paid service.
```

The fills stay readable on both a light and a dark page, which is why they are
set explicitly rather than left to the theme.

**Keep it drawable:**

- **Quote a label that holds punctuation** Mermaid treats as syntax:
  `A["Read config (YAML)"]`. Break a long label with `<br/>`.
- **Escape a leading step number**: write `A["4\. Voice the script"]`. Mermaid
  reads a label starting with `4. ` as a Markdown list and draws an error in the
  box instead of the text.
- **Draw top to bottom** with `flowchart TB`. Left to right spreads a dozen
  steps too wide to read once arrows cross lanes. Mermaid places `subgraph`
  lanes in reverse order of declaration, so declare the rightmost lane first; a
  lane that holds only external services may land below the others, which is
  fine.
