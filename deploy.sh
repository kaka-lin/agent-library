#!/usr/bin/env bash
# Link this repo (the source of truth) into every agent runtime.
#   - skills/    : one symlink per skill folder (skills/<category>/<name>/),
#     beside each runtime's other skills (gstack's, plugins'). Linking the
#     folder rather than SKILL.md keeps SKILL.md a regular file, which Codex
#     requires. A skill's gitignored `.env` travels with its folder, so don't
#     share this repo as-is.
#   - rules/     : one symlink per rule file, flattened out of its category
#     folder because Antigravity scans only the first level.
#     global-rules.md is instead linked as each runtime's always-on entry.
# Only entries named after something in this repo are ever touched. An existing
# symlink is replaced; a real file or folder is someone's work, so it is left
# alone, reported, and makes the script exit 1. A link into this repo whose
# source is gone (a deleted or renamed skill or rule) is removed.
# Idempotent: safe to re-run at any time.
set -euo pipefail

# Override the deployment root for isolated verification without changing HOME.
DEPLOY_HOME="${AGENT_LIBRARY_HOME:-$HOME}"

REPO="$(cd "$(dirname "$0")" && pwd)"
SKILLS_SRC="$REPO/skills"
RULES_SRC="$REPO/rules"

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

conflicts=0

# Point `target` at `source`. -n replaces a link to a folder instead of writing
# inside that folder.
link() {
    local source="$1" target="$2"
    if [ -e "$target" ] && [ ! -L "$target" ]; then
        echo "not linked, a real file or folder is in the way: $target" >&2
        conflicts=$((conflicts + 1))
        return
    fi
    ln -sfn "$source" "$target"
}

# Remove links in `dir` that point into this repo but no longer resolve.
prune() {
    local dir="$1" entry
    for entry in "$dir"/*; do
        [ -L "$entry" ] && [ ! -e "$entry" ] || continue
        case "$(readlink "$entry")" in "$REPO"/*) ;; *) continue ;; esac
        rm "$entry"
        echo "removed stale link: $entry"
    done
}

mkdir -p "${SKILL_TARGETS[@]}" "${RULE_TARGETS[@]}" "$DEPLOY_HOME/.gemini"

# Entries
for target in "${ENTRY_TARGETS[@]}"; do
    link "$RULES_SRC/global-rules.md" "$target"
done
echo "linked global-rules.md → ${#ENTRY_TARGETS[@]} entries"

# Rules: auto-discovered, so a new rule file needs only a re-run.
for dir in "${RULE_TARGETS[@]}"; do
    for src in "$RULES_SRC"/*.md "$RULES_SRC"/*/*.md; do
        name="$(basename "$src")"
        case "$RULE_SKIP" in *" $name "*) continue ;; esac
        link "$src" "$dir/$name"
    done
    echo "linked rules → $dir"
done

# Skills: skills/<category>/<name>/ deploys as <name>, so the categories are
# invisible to the runtimes.
for dir in "${SKILL_TARGETS[@]}"; do
    for skill in "$SKILLS_SRC"/*/*/; do
        # Skips an unmatched glob.
        [ -f "$skill/SKILL.md" ] || continue
        link "${skill%/}" "$dir/$(basename "$skill")"
    done
    echo "linked skills → $dir"
done

for dir in "${RULE_TARGETS[@]}" "${SKILL_TARGETS[@]}"; do
    prune "$dir"
done

if [ "$conflicts" -gt 0 ]; then
    echo "$conflicts not linked: move or delete the paths above, then re-run" >&2
    exit 1
fi
