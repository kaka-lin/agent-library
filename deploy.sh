#!/usr/bin/env bash
# Link this repo (the source of truth) into every agent runtime.
#   - skills/    : one symlink per skill folder (skills/*/ and
#     skills/third-party/*/), beside each runtime's other
#     skills (gstack's, plugins'). Linking the folder rather than SKILL.md keeps
#     SKILL.md a regular file, which Codex requires. A skill's gitignored `.env`
#     travels with its folder, so don't share this repo as-is.
#   - rules/     : one symlink per rule file; edits are live everywhere.
#     global-rules.md is instead linked as each runtime's always-on entry.
# Only entries named after something in this repo are ever touched. Anything
# replaced is moved under ~/.agent-library-backups/, never deleted, and never
# left inside a skills dir where it would be scanned as a skill.
# Idempotent: a re-run with nothing changed prints only the summary lines.
set -euo pipefail

# Override the deployment root for isolated verification without changing HOME.
DEPLOY_HOME="${AGENT_LIBRARY_HOME:-$HOME}"

REPO="$(cd "$(dirname "$0")" && pwd)"
SKILLS_SRC="$REPO/skills"
RULES_SRC="$REPO/rules"
BACKUP_DIR="$DEPLOY_HOME/.agent-library-backups/$(date +%Y%m%d-%H%M%S)"

# The always-on entry each runtime reads every turn. ~/.gemini/GEMINI.md is the
# global entry the Antigravity docs list for the app, the IDE and the agy CLI.
ENTRY_TARGETS=(
  "$DEPLOY_HOME/.claude/CLAUDE.md"
  "$DEPLOY_HOME/.codex/AGENTS.md"
  "$DEPLOY_HOME/.gemini/GEMINI.md"
)

# One skills dir per runtime. Codex's official personal dir is ~/.agents/skills;
# it still scans the legacy ~/.codex/skills too, so deploying to both would list
# a skill twice.
SKILL_TARGETS=(
  "$DEPLOY_HOME/.claude/skills"
  "$DEPLOY_HOME/.agents/skills"
  "$DEPLOY_HOME/.gemini/config/skills"
)

RULE_TARGETS=(
  "$DEPLOY_HOME/.claude/rules"
  "$DEPLOY_HOME/.codex/rules"
  "$DEPLOY_HOME/.gemini/config/rules"
)

# Not per-runtime rules: README.md is repo docs, global-rules.md is the entry.
RULE_SKIP=" README.md global-rules.md "

# Move an existing entry into the backup tree, keeping its path under HOME so
# entries with the same name in different runtimes never collide.
backup() {
    local target="$1" dest
    dest="$BACKUP_DIR/${target#"$DEPLOY_HOME"/}"
    mkdir -p "$(dirname "$dest")"
    mv -f "$target" "$dest"
    echo "backup → $dest"
}

# Point `target` at `source`; never write through an existing link.
link_file() {
    local source="$1" target="$2"
    if [ -L "$target" ] && [ "$(readlink "$target")" = "$source" ]; then
        return
    fi
    if [ -d "$target" ] && [ ! -L "$target" ]; then
        echo "refusing to replace directory: $target" >&2
        return 1
    fi
    if [ -e "$target" ] || [ -L "$target" ]; then
        backup "$target"
    fi
    ln -s "$source" "$target"
}

# Point a skill folder at the repo copy. An identical real copy is removed; a
# drifted one is the user's work and goes to the backup tree.
link_dir() {
    local source="$1" target="$2"
    if [ -L "$target" ] && [ "$(readlink "$target")" = "$source" ]; then
        return
    fi
    if [ -d "$target" ] && [ ! -L "$target" ]; then
        if diff -rq "$target" "$source" >/dev/null 2>&1; then
            rm -rf "$target"
        else
            backup "$target"
        fi
    elif [ -e "$target" ] || [ -L "$target" ]; then
        backup "$target"
    fi
    ln -s "$source" "$target"
}

mkdir -p "${SKILL_TARGETS[@]}" "${RULE_TARGETS[@]}" "$DEPLOY_HOME/.gemini"

# Entries
for target in "${ENTRY_TARGETS[@]}"; do
    link_file "$RULES_SRC/global-rules.md" "$target"
done
echo "linked global-rules.md → ${#ENTRY_TARGETS[@]} entries"

# Rules: auto-discovered, so a new rule file needs only a re-run.
for dir in "${RULE_TARGETS[@]}"; do
    for src in "$RULES_SRC"/*.md; do
        name="$(basename "$src")"
        case "$RULE_SKIP" in *" $name "*) continue ;; esac
        link_file "$src" "$dir/$name"
    done
    echo "linked rules → $dir"
done

# Skills: our own at skills/*/, upstream copies at skills/third-party/*/; both
# deploy under their own name, so the split is invisible to the runtimes.
for dir in "${SKILL_TARGETS[@]}"; do
    for skill in "$SKILLS_SRC"/*/ "$SKILLS_SRC"/third-party/*/; do
        # Skips third-party/ itself and an unmatched glob.
        [ -f "$skill/SKILL.md" ] || continue
        link_dir "${skill%/}" "$dir/$(basename "$skill")"
    done
    echo "linked skills → $dir"
done
