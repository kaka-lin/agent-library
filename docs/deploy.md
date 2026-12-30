# 部署說明

`deploy.sh` 把本 repo 的規則和 skill 以 symlink 連到三個 Agent，所以改這裡的檔案就等於改到三個 Agent。

## 📍 部署位置

| 類型 | Claude Code | Codex | Antigravity（IDE、app、`agy` CLI） |
| ---- | ---- | ---- | ---- |
| 全域入口（`rules/global-rules.md`） | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `~/.gemini/GEMINI.md` |
| 其他規則（`rules/` 裡其餘的 `.md`，逐檔，不含分類） | `~/.claude/rules/` | `~/.codex/rules/` | `~/.gemini/config/rules/` |
| Skills（`skills/<分類>/<名稱>/`，逐資料夾，不含分類） | `~/.claude/skills/` | `~/.agents/skills/` | `~/.gemini/config/skills/` |

- **Skill 整個資料夾連過去**，而不是只連 `SKILL.md`：Codex 會略過本身是 symlink 的 `SKILL.md`，而且這樣才能和各 Agent 既有的 skills（gstack、plugins）並存在同一個目錄。
- **Codex 的 skills 只放 `~/.agents/skills/`**：這是官方的個人 skills 位置。Codex 仍會掃描舊的 `~/.codex/skills/`，兩邊都放同一個 skill 會在清單裡出現兩次，所以部署不寫那裡。這個目錄也放著 `npx skills add -g` 裝的本體（例如 agent-browser），部署只動本 repo 的名稱，整理時不要整個刪掉，見 [skills/external.md](../skills/external.md)。
- **Codex 不會自動載入 `~/.codex/rules/` 的規則**：它只讀全域入口 `~/.codex/AGENTS.md`，是入口裡的指示讓它在需要時去讀那裡的 `.md`。
- **Antigravity 的入口和其他設定不在同一層**：全域入口是 `~/.gemini/GEMINI.md`，其餘規則和 skills 在 `~/.gemini/config/`。IDE、app 和 `agy` CLI 都讀這兩處。
- **Antigravity 的 skills 不放 `~/.gemini/antigravity-cli/skills/`**：官網把它列為 CLI 的全域 skills 位置，但 `agy` 1.3.4 實測不讀它，只讀 `~/.gemini/config/skills/`。
- **只動本 repo 擁有的名稱**：同名的舊連結直接換掉；同名的真實檔案或資料夾不會動，腳本會印出路徑並以錯誤結束，自己移走或刪掉後再重跑。來源已從本 repo 刪除或改名的舊連結會自動移除。

## 🚧 不屬於本 repo、不要刪的目錄

部署不會寫入這些目錄，但裡面放的是別的工具的東西，刪掉會讓它們失效：

| 目錄 | 裡面是什麼 |
| ---- | ---- |
| `~/.claude/plugins/` | Claude Code 安裝的 plugin，例如 superpowers、ponytail |
| `~/.gemini/config/plugins/` | Antigravity 安裝的 plugin（`agy plugin install`），例如 superpowers、ponytail |
| `~/.codex/skills/` | Codex 內建的 `.system/`，以及 gstack 安裝給 Codex 的 `gstack-*` |
| `~/.gemini/antigravity-cli/` | `agy` CLI 的對話、狀態、權限設定 `settings.json`；`skills/` 是 gstack 安裝給 Antigravity 的本體，`~/.gemini/config/skills/` 裡的 `gstack-*` 都連到這裡 |
| `~/.gemini/antigravity-ide/` | IDE 的對話、狀態，以及內建 skills（`builtin/`） |
| `~/.gemini/antigravity/` | 2.0 app 的對話與狀態 |

## 🔁 `gstack upgrade` 之後

gstack 只更新 `~/.gemini/antigravity-cli/skills/`，不會在 `~/.gemini/config/skills/` 補連結。多出新的 `gstack-*` 時要手動補 symlink，否則 Antigravity 看不到。

## 🧪 修改 `deploy.sh` 之後

平常部署不需要這一節。改了 `deploy.sh` 本身時，先檢查語法，再部署到一個臨時目錄試跑；`AGENT_LIBRARY_HOME` 會被當成家目錄，你真正的設定不會被動到：

```bash
bash -n deploy.sh
AGENT_LIBRARY_HOME="$(mktemp -d)" ./deploy.sh
```

確認沒問題再正式跑 `./deploy.sh`，然後確認 Codex 每個 skill 只出現一次：

```bash
codex debug prompt-input "hi" | grep -o '[a-z-]*/SKILL.md' | sort | uniq -d
```

本 repo 的 skill 都不該出現在輸出裡。`gstack-upgrade` 會出現，那是 gstack 自己在 `~/.codex/skills/` 裡放了兩份，跟本 repo 無關。
