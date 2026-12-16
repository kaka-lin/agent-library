---
name: git-commit-helper
description: Generate clear Conventional Commits messages from staged Git changes only. Use when the user asks to write, draft or improve a commit message.
---

# Git Commit Helper

## Input: Staged Changes Only

Describe exactly what `git diff --staged` contains — nothing unstaged, untracked or planned. A file that is not in the staged diff is not mentioned.

Read the input in this order:

1. `git diff --staged`
2. `git diff`, only when the user says everything will be committed
3. A staged diff or patch the user pasted

If there is no staged diff, ask before writing a message.

## Follow the Repository First

Before writing, read how this repository already writes commits:

1. `git log --oneline -10`
2. A commitlint config (`commitlint.config.js`, `.commitlintrc*`), if present
3. `CONTRIBUTING.md`, if present

Where they differ from this skill (types, scopes, casing, footers), follow the repository.

## Output Format

```text
<type>[optional scope]: <short description>

[optional body]

[optional footer]
```

## Commit Types

| Type | Meaning |
| --- | --- |
| feat | New feature |
| fix | Bug fix |
| docs | Documentation |
| style | Formatting / lint (no logic change) |
| refactor | Refactor without behavior change |
| perf | Performance improvement |
| test | Add or update tests |
| build | Build system or dependencies |
| ci | CI configuration |
| chore | Other maintenance |
| revert | Revert an earlier commit |

### Choosing Between `docs` and Behavioral Types

`docs` applies to documentation *about* code — READMEs, comments, usage guides.

When a file's content *is* the product — prompts, skills, rules, agent instructions, behavior-as-config — classify by its behavioral impact instead, because editing the file changes what the artifact actually does:

- New capability or output behavior → `feat`
- Corrected behavior → `fix`
- Restructure with no behavioral change → `refactor`

For example, editing a skill's examples so it starts producing a new commit form is `feat`, not `docs` — the skill's observable output changes, even though only Markdown was touched.

## Writing Rules

These apply to the whole message — summary line, body and footer:

- Never include secrets, credentials, customer or organization names, emails or other personal data, even when the diff shows them; describe the technical change instead.

### Summary Line

- Imperative mood (`add`, `fix`, `remove`)
- ≤ 72 characters, including `type(scope):`
- Lowercase type; the description's casing follows the repository's recent commits, lowercase when there is no convention
- No trailing period

### Scope

- Optional, per the Conventional Commits spec.
- Include it when the staged change maps to one clear area — it lets readers see the blast radius at a glance (`feat(auth):`, `refactor(db):`).
- Omit it when the change spans several areas with no single owner, or the project has no meaningful sub-areas (`chore: bump dependencies`).
- Keep scope names consistent within a project; reuse existing ones.

### Body

- Explain **why** the change exists and its behavioral or structural impact.
- Prefer bullet points.
- One logical change per commit; if the staged diff mixes several, say so and suggest splitting.

### Footer

- Reference issues as Git trailers, `Token: value`: `Refs: #123`, `Closes: #456`. Git reads only this form as a trailer.
- Mark breaking changes with `!` after the type and a `BREAKING-CHANGE:` footer. Write it with the hyphen: `BREAKING CHANGE:` has a space, so Git stops reading every trailer in the footer, `Refs:` included.

## Examples

Match the form to the change, not habit.

With a scope — one clear area:

```text
feat(auth): add JWT authentication

- Implement token-based login
- Add token validation middleware
```

Without a scope — a cross-cutting change:

```text
fix: prevent crash on null profile data

Add null checks before accessing nested fields.
```

A breaking change:

```text
feat(api)!: change response format

BREAKING-CHANGE: Responses now follow the JSON:API specification.
```
