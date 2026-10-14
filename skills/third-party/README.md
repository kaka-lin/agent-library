# 第三方 Skills

這裡的 skill 從上游 repo 複製而來，不是自己寫的。各自附上游的授權檔，部署時和 `skills/` 下的其他 skill 一樣，名稱就是資料夾名稱。以下指令都在 repo 根目錄執行。

## 目前收錄

`grilling` 與 `grill-me` 來自 [mattpocock/skills](https://github.com/mattpocock/skills)（MIT）。

| Skill | 已同步到的上游 commit | 和上游的差異 |
| ---- | ---- | ---- |
| `grilling` | `95249b0`（2026-10-07） | 無 |
| `grill-me` | `fcf0071`（2026-08-15） | 第 7 行「Call the Skill tool with "grilling"」改成通用寫法，因為 Codex 和 Antigravity 沒有 Skill tool |

## 檢查上游有沒有新版

印出兩個 skill 在上游最近一次修改的 commit，跟上表不同就該更新。

```bash
for n in grilling grill-me; do
  curl -s "https://api.github.com/repos/mattpocock/skills/commits?path=skills/productivity/$n&per_page=1" \
    | python3 -c "import json,sys; c=json.load(sys.stdin)[0]; print('$n', c['sha'][:7], c['commit']['committer']['date'][:10])"
done
```

## 更新

重新下載，再套回 `grill-me` 的修改。skill 是 symlink 部署，不用重跑 `./deploy.sh`。

```bash
for n in grilling grill-me; do
  for f in SKILL.md agents/openai.yaml; do
    curl -fsSL "https://raw.githubusercontent.com/mattpocock/skills/main/skills/productivity/$n/$f" -o "skills/third-party/$n/$f"
  done
done
sed -i '' 's/^Call the Skill tool with "grilling"\.$/Load the `grilling` skill and follow it for the user'"'"'s plan or design./' skills/third-party/grill-me/SKILL.md
git diff skills/third-party
```

看 `git diff` 確認這次改了什麼。若上游改寫了 `grill-me` 那一行，替換會對不上，diff 裡會看到原文還在，要手動改。最後更新上表的 commit。

## 新增第三方 Skill

1. 把上游的 skill 資料夾複製到 `skills/third-party/<名稱>/`，連同 `LICENSE` 一起。
2. 在[目前收錄](#目前收錄)記下來源 repo、授權、同步到的 commit，以及為了跨 Agent 相容做的修改。
3. 重跑 `./deploy.sh`。
