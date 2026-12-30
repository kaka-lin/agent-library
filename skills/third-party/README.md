# 第三方 Skills

這裡的 skill 從上游 repo 複製而來，不是自己寫的。各自附上游的授權檔，部署時和 `skills/` 下的其他 skill 一樣，名稱就是資料夾名稱。以下指令都在 repo 根目錄執行。

## 命名

一律命名為 `<上游作者>-<上游名稱>`，資料夾名稱和 `SKILL.md` 的 `name` 都改成這個，例如 `mattpocock-code-review`。

- **看得出來源**：和自己寫的 skill 放在一起時，一眼分得出哪些是複製來的、該去哪個上游同步。
- **避開同名衝突**：Claude Code 的內建 skill（例如 `/code-review`）會被同名的個人 skill 蓋掉，加了前綴就不會撞名。
- **不用冒號**：`mattpocock:code-review` 這種命名空間只有 plugin 才有，而 skill 的 `name` 只能用小寫英數字和連字號。

## 目前收錄

以下都來自 [mattpocock/skills](https://github.com/mattpocock/skills)（MIT）。每一個都改了 `name`，下表只列改名以外的差異。

| Skill | 上游路徑 | 已同步到的上游 commit | 和上游的差異 |
| ---- | ---- | ---- | ---- |
| `mattpocock-grilling` | `skills/productivity/grilling` | `1fffdf0`（2026-12-09） | 無 |
| `mattpocock-grill-me` | `skills/productivity/grill-me` | `fcf0071`（2026-08-15） | 第 7 行「Call the Skill tool with "grilling"」改成通用寫法並指向 `mattpocock-grilling`，因為 Codex 和 Antigravity 沒有 Skill tool |
| `mattpocock-code-review` | `skills/engineering/code-review` | `665a2d0`（2026-12-14） | 第 13 行「沒有 issue tracker 就叫使用者跑 `/setup-matt-pocock-skills`」改成跳過 tracker、改用其他 spec 來源，因為沒有安裝 setup，也不一定有 issue tracker |
| `mattpocock-pr` | `skills/engineering/pr` | `e484a80`（2026-09-24） | 無；另附上游的 `CREDITS.md` |

## 檢查上游有沒有新版

印出每個 skill 在上游最近一次修改的 commit，跟上表不同就該更新。

```bash
for p in productivity/grilling productivity/grill-me engineering/code-review engineering/pr; do
  curl -s "https://api.github.com/repos/mattpocock/skills/commits?path=skills/$p&per_page=1" \
    | python3 -c "import json,sys; c=json.load(sys.stdin)[0]; print('$p', c['sha'][:7], c['commit']['committer']['date'][:10])"
done
```

## 更新

重新下載，再套回改名，以及 `mattpocock-grill-me`、`mattpocock-code-review` 的修改。skill 是 symlink 部署，不用重跑 `./deploy.sh`。

```bash
for p in productivity/grilling productivity/grill-me engineering/code-review engineering/pr; do
  n="mattpocock-$(basename "$p")"
  for f in SKILL.md agents/openai.yaml; do
    curl -fsSL "https://raw.githubusercontent.com/mattpocock/skills/main/skills/$p/$f" -o "skills/third-party/$n/$f"
  done
  sed -i '' "2,/^---\$/s/^name: .*/name: $n/" "skills/third-party/$n/SKILL.md"
done
sed -i '' 's/^Call the Skill tool with "grilling"\.$/Load the `mattpocock-grilling` skill and follow it for the user'"'"'s plan or design./' skills/third-party/mattpocock-grill-me/SKILL.md
sed -i '' 's/^The issue tracker should have been provided to you\. If not, tell the user to run `\/setup-matt-pocock-skills`\.$/If no issue tracker is configured, skip the tracker lookup in step 2 and use the other spec sources./' skills/third-party/mattpocock-code-review/SKILL.md
git diff skills/third-party
```

看 `git diff` 確認這次改了什麼。若上游改寫了 `grill-me` 或 `code-review` 被替換的那一行，替換會對不上，diff 裡會看到原文還在，要手動改。最後更新上表的 commit。

## 新增第三方 Skill

1. 把上游的 skill 資料夾複製到 `skills/third-party/<上游作者>-<上游名稱>/`，連同 `LICENSE` 一起，再把 `SKILL.md` 的 `name` 改成同一個名稱。
2. 在[目前收錄](#目前收錄)記下上游路徑、同步到的 commit，以及為了跨 Agent 相容做的修改；上游不是 mattpocock 的話，另外記來源 repo 和授權。
3. 把它加進[檢查上游](#檢查上游有沒有新版)和[更新](#更新)的指令。
4. 重跑 `./deploy.sh`。
