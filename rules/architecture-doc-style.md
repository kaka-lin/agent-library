---
name: architecture-doc-style
description: "Architecture documentation authoring — where architecture documents live (one per program, or a service map plus one per feature), a code walkthrough (ARCHITECTURE.md) of how a program actually runs: the opening swimlane diagram, one collapsible block per step, the sections that follow, and the HTML twin"
trigger: model_decision
paths:
  - "**/ARCHITECTURE.md"
  - "**/ARCHITECTURE.html"
---

# Architecture Documentation Style & Conventions

An architecture document is read by an engineer about to change the program, or
debugging it. They want the whole run on one screen first, then the one step
they care about in detail, without scrolling past the other ten. Everything
below serves that: a diagram up front, every step folded until opened, and the
reference sections after.

**Apply when:** writing or editing `ARCHITECTURE.md`, and its HTML twin.

This guide assumes [markdown-code-style.md](markdown-code-style.md). Only the
architecture-specific rules are here.

## 1. Two Kinds of Architecture Document

| | Specification (`SPEC_ARCHITECTURE.md`) | Code walkthrough (`ARCHITECTURE.md`) |
| --- | --- | --- |
| Answers | What the system must do, and how it is accepted | How the program actually runs |
| Written | Before building, or when requirements change | Once the feature is settled, then kept in step with the code |
| Typical sections | Purpose, terms, requirements, interfaces, acceptance | Flow, program structure, extension points, failure handling |

This guide covers the **code walkthrough**. A specification states intent the
code must meet; a walkthrough states what the code does today. Mixing them
produces a document nobody can trust: a reader cannot tell whether a sentence
is a promise or a description.

The specification's conventions are not written yet. When one is next needed,
derive them from a finished specification and add them here.

## 2. One Program or Many Features

Where the documents live depends on what the repository holds:

| Repository | Documents |
| --- | --- |
| One program, or several independent programs such as agent skills | One walkthrough per program: `docs/ARCHITECTURE.md`, or `docs/<program>/ARCHITECTURE.md` beside that program's other documents |
| One service with many features | A [service map](#21-the-service-map) at `docs/ARCHITECTURE.md`, plus a walkthrough at `docs/<feature>/ARCHITECTURE.md` for each feature that needs one |

**A feature gets its own walkthrough** when it has a flow of its own worth a
diagram: several steps, and an external service, a pause for a person or a
paid call among them. Any other feature gets a paragraph in the service map.
Name the folder after the feature in English kebab-case, the same name its
document in `docs/features/` uses.

**A feature still being tested or discussed stays out.** Until it is settled,
its behaviour changes too often to walk through, so only its `docs/features/`
document is updated.

**Technical reasons sit beside the step they explain**: why it runs in this
order, why it has a fallback. Product decisions and the discussion behind them
stay in the design document.

### 2.1 The Service Map

The service map is the first document a newcomer reads: what the service is
made of and where each feature lives. It is a map, not a walkthrough, so it
names things and links onward without explaining any one flow step by step.

1. `# <service name> Architecture` and one paragraph: what the service does,
   who calls it, and where the API reference and deployment notes live.
2. `## Structure`: a `text` block of the layers or top-level modules, one line
   each, saying what each knows and what it does not.
3. `## Request Path`: how one request passes through those layers, in a few
   lines or one small diagram, using a typical feature as the example.
4. `## Features`: a table of every settled feature — what it does for the user, its
   entry module, and its walkthrough link, or a short paragraph below the table
   for a feature without one.
5. Shared mechanisms, one `##` each: configuration, storage, background jobs,
   authentication, whatever several features rely on.

Keep it short enough to read in one sitting. A section that starts explaining
a single feature's steps belongs in that feature's walkthrough.

## 3. Opening

1. `# <program or feature name> Architecture` as the only H1.
2. One paragraph: what the document covers, and where the rest lives — the
   agent's instructions, third-party API details, deployment, the design
   document, and the service map when there is one. Link each.
3. `## Flow` with the diagram, then the steps.

## 4. The Flow Diagram

Open `## Flow` with one diagram that shows the whole run, drawn as
[diagram-style.md](diagram-style.md) says. A reader who sees nothing else should
still know who does each step and in what order.

### 4.1 Lanes Are the Actors

Draw one lane per actor, the part of the system that performs a step.
Choose the actors by the program, not by a fixed list:

| Program | Lanes |
| --- | --- |
| An agent skill: an agent drives a script | agent｜program (name its entry point)｜external services |
| A service called by other programs | caller｜service｜external services |
| A batch job | scheduler｜job｜external services |

Put a step in the lane of whoever performs it. A step the agent performs by
reading the program's output belongs to the agent, not the program.

### 4.2 Keep It Drawable

- **Node text is the step's name**, the same words as its `<summary>` below.
  Detail goes in the step, not the box.
- **One diagram.** When the run has more than about fifteen steps, group
  consecutive steps of one lane into a single node and list them in its block.
- **External services are nodes**, linked from the steps that call them, so the
  diagram shows every outside dependency without a separate list.

## 5. Steps

Under the diagram, give each step one collapsible block, in run order:

```markdown
<details>
<summary>4. Voice the script</summary>

The whole script is voiced in one request, so the voice does not drift between
shots. Returns the start and end time of every line.

- Calls: ElevenLabs text-to-speech
- Stops here with `--stop-after voice`

</details>
```

- **Leave a blank line after `<summary>` and before `</details>`.** GitHub
  and the HTML twin show the block's content as plain text without them.
- **Number the summaries** when another document refers to steps by number,
  such as the agent's instructions. Keep the numbers in step with it. A step
  that document does not number, such as a pause for someone's approval, gets
  an unnumbered summary.
- **State who performs the step** when the summary does not, and name the files
  it reads and writes, the options that stop or skip it, and why it sits where
  it does when the order matters. A step that exists to catch a problem before
  money is spent says so.
- **Text outside the blocks stays short**: one paragraph before them for what
  holds across all steps, such as where a run's files live; one after for
  options that change the whole run.

## 6. After the Flow

Reference sections follow, each a `##` heading, open rather than collapsed —
a reader arrives at them by link or search, already knowing what they want:

- **Program structure**: a `text` block of the modules, one line each, saying
  what the module knows and, where it matters, what it does not.
- **How to extend**: the steps to add the thing that varies, such as one more
  model or platform.
- **Topic sections**: one per mechanism a reader must understand before
  changing it, such as caching, retries, how a paid job avoids being paid for
  twice.
- **Failure handling**: what happens on each kind of failure, and what is safe
  to re-run.

## 7. The HTML Twin

When the repo keeps an `ARCHITECTURE.html` beside the `.md`, regenerate it with
the `doc-to-html` skill after every edit, in the same change. Never edit the HTML
by hand: the next run replaces it.
