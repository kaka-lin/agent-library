# Global Rules

Every agent loads this file on every turn. It says where the rule files are and
which one to read for the task at hand; the rules themselves live in those
files.

## Where the Rules Are

Use the first location that has the file:

1. **The current repository's `./rules/`** — project-specific rules.

2. **The current agent's global rules directory**:

    - Claude Code: `~/.claude/rules/`
    - Codex: `~/.codex/rules/`
    - Antigravity: `~/.gemini/config/rules/`

3. **Another agent's directory** from the list above. All three link to one
    source, so a file missing from one is missing from all.

## Which Rule to Read

Before starting, read every rule whose row matches the task. If its content is
already in your context — Claude Code loads some rules automatically — do not
read it again.

| Task | Read |
| --- | --- |
| Any development task | `workflow-policy.md`, and announce the task's tier before any work |
| Writing or modifying Python | `python-code-style.md` **and** `python-architecture.md` — both, because a change that looks local is exactly the one that adds a second entry point or puts a credential in the wrong file. Manage packages with uv |
| Writing Markdown | `markdown-code-style.md` |
| `API_REFERENCE.md`, `THIRD_PARTY_APIS.md` or their HTML twins | `api-doc-style.md`, in addition to the Markdown rule |
| `ARCHITECTURE.md` or its HTML twin | `architecture-doc-style.md`, in addition to the Markdown rule |
| Drawing a flow diagram for a document | `diagram-style.md` |

## Precedence

- **The repository's own configuration wins.** `pyproject.toml`,
  `.editorconfig` or a local `./rules/` overrides these rules; never change it
  to match them.
- **`workflow-policy.md` overrides any skill's or plugin's "always invoke"
  mandate**, and the user's explicit instructions override the policy.
- **If a rule file is missing from every location, stop and ask the user** where
  it is rather than guessing its content.
