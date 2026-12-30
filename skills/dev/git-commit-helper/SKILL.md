---
name: git-commit-helper
description: Write clear Conventional Commits messages for the changes about to be committed. Use whenever drafting a commit message, including the draft shown to the user for confirmation at the end of a task, or when the user asks to write or improve one.
---

# Git Commit Helper

## Input: What Will Be Committed

Describe exactly what the commit will contain. A file that will not be in it is not mentioned.

- **Something is staged**: `git diff --staged` is the commit. Ignore unstaged and untracked files.
- **Nothing is staged**: the commit is the files this task changed. Read `git status --short`, `git diff -- <files>` and any new files, and list the files beside the draft so the user confirms both. Leave out changes the task did not make.
- **The user pasted a diff or patch**: use that.

If it is unclear which changes belong in the commit, ask before writing. Drafting never stages or commits anything.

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
- Include it when the change maps to one clear area — it lets readers see the blast radius at a glance (`feat(auth):`, `refactor(db):`).
- Omit it when the change spans several areas with no single owner, or the project has no meaningful sub-areas (`chore: bump dependencies`).
- Keep scope names consistent within a project; reuse existing ones.

### Body

- Leave it out when the summary line already says everything, as with a typo or a rename.
- Otherwise open with one or two sentences on **why** the change exists: the problem, or what was wrong before. The diff already shows what changed.
- Take the reason from the diff, the conversation or a linked issue. If none of them shows it, ask the user; never invent one.
- Add bullets after that only for several parallel changes the reader needs listed. Never write a body of bullets alone.
- Wrap lines at 72 characters.
- One logical change per commit; if the changes mix several, say so and suggest splitting.

### Footer

- Reference issues as Git trailers, `Token: value`: `Refs: #123`, `Closes: #456`. Git reads only this form as a trailer.
- Mark breaking changes with `!` after the type and a `BREAKING-CHANGE:` footer. Write it with the hyphen: `BREAKING CHANGE:` has a space, so Git stops reading every trailer in the footer, `Refs:` included.

## Examples

Match the form to the change, not habit.

No body — the summary line says it all:

```text
docs: fix typo in the setup guide
```

A reason in prose — most changes:

```text
fix: prevent crash on null profile data

Accounts created through SSO have no profile until their first edit, so
opening the settings page crashed for them.
```

A reason, then bullets — several parallel changes, with a scope for the one clear area:

```text
feat(auth): add JWT authentication

Server-side sessions tie each user to one instance, which blocks running
more than one behind the load balancer.

- Issue a signed token at login
- Validate the token in middleware
- Expire tokens after 24 hours
```

A breaking change:

```text
feat(api)!: change response format

Clients had to special-case every endpoint because each returned its own
shape.

BREAKING-CHANGE: Responses now follow the JSON:API specification.
```
