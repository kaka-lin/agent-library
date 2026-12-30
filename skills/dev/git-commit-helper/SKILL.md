---
name: git-commit-helper
description: Write clear Conventional Commits messages for the changes about to be committed. Use whenever drafting a commit message, including the draft shown to the user for confirmation at the end of a task, or when the user asks to write or improve one.
---

# Git Commit Helper

Draft a message that tells a reader the key points of this change in a few seconds. Drafting never stages or commits anything.

## Format

```text
<type>[optional scope]: <what this commit does>

<one sentence: the point of the change>

- <key change>
- <key change>

[optional footer]
```

- **Title**: imperative mood, lowercase type, no trailing period, at most 72 characters.
- **Summary**: one sentence saying what the change achieves or fixes. Not the history behind it, and not the title reworded.
- **Bullets**: only the changes a reader must know to understand this commit, one short line each, starting with a verb. Merge related edits, and leave out details the diff already shows. Fewer is better.
- **Small change**: when the title says it all, such as a typo or a rename, write only the title. When there is a single key change, write the title and the summary without bullets.

Wrap lines at 72 characters.

## Steps

1. **Find what will be committed.**

    - Something is staged: `git diff --staged` is the commit. Ignore everything else.
    - Nothing is staged: the commit is the files this task changed. Read `git status --short`, `git diff -- <files>` and any new files, and list the files beside the draft so the user confirms both.
    - The user pasted a diff: use that.

    If it is unclear which changes belong, ask. If they mix unrelated changes, suggest splitting them.

2. **Follow the repository.** Read `git log --oneline -10`, and the commitlint config and `CONTRIBUTING.md` if present. Their types, scopes, casing and footers win over this skill.

3. **Write the message**, then check every line against the diff:

    - It states something this commit changes. When the changed file is itself a set of rules or a prompt, say what changed in it; do not restate its content.
    - It is true. Take the purpose from the diff, the conversation or a linked issue; if none shows it, ask the user instead of inventing one.
    - It contains no secrets, customer or organization names, emails or other personal data.

## Types

| Type | Meaning |
| --- | --- |
| feat | New feature |
| fix | Bug fix |
| docs | Documentation about the code: READMEs, comments, guides |
| style | Formatting, no logic change |
| refactor | Restructure without behavior change |
| perf | Performance improvement |
| test | Add or update tests |
| build | Build system or dependencies |
| ci | CI configuration |
| chore | Other maintenance |
| revert | Revert an earlier commit |

When a file's content is the product, such as a prompt, a skill or an agent rule, choose the type by the effect on behavior, not `docs`: new or different output is `feat`, corrected behavior is `fix`, a restructure is `refactor`.

**Scope**: add it when the change belongs to one clear area, reusing the names already in the log. Leave it out when the change spans several areas.

## Footer

- Reference issues as `Refs: #123` or `Closes: #456`.
- Mark a breaking change with `!` before the colon and a `BREAKING-CHANGE:` footer. Keep the hyphen: with a space, Git stops reading the footer's trailers.

## Examples

Several key changes:

```text
feat(auth): add JWT authentication

Let users stay signed in when requests reach different servers.

- Issue a signed token at login
- Validate the token in middleware
- Expire tokens after 24 hours
```

One key change:

```text
fix(profile): handle accounts without a profile

Stop the settings page from crashing for new SSO accounts.
```

Small change:

```text
docs: fix typo in the setup guide
```

Breaking change:

```text
feat(api)!: return errors in the JSON:API format

Give clients one error shape across all endpoints.

- Replace the per-endpoint error bodies with a shared one
- Return validation errors as a list

BREAKING-CHANGE: Clients must read errors from the `errors` array.
```
