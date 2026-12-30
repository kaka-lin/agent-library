# 🤖 Agent Library

一個專門收集 **Agent 資源** 的資源庫，包含 Skills 和 Rules，部署給 Claude Code、Codex 與 Antigravity 共用。本 repo 是**單一真源**：部署出去的都是 symlink，改這裡就等於改到三個 Agent。

## 🚀 快速開始

需求：macOS 或 Linux、`bash`。

```bash
./deploy.sh
```

完成後：

- **開一個新對話**：三個 Agent 都只在開對話時載入規則。
- **有些 skill 需要憑證**：例如 `publish-md-to-confluence`，要在它的資料夾裡把 `.env.example` 複製成 `.env` 再填值，見各 skill 的 `SKILL.md`。

之後要更新什麼、何時要重跑，見[日常維護](#-日常維護)。

## 📁 目錄結構

| 目錄 | 內容 |
| ---- | ---- |
| `docs/` | AGENTS.md、Rules、SKILL.md 在三個 Agent 裡的用法說明 |
| `rules/` | 全域入口 `global-rules.md`，流程政策 `workflow-policy.md`，以及依用途分成 `python/`、`docs/`、需要時才讀的規則，見 [rules/README.md](rules/README.md) |
| `skills/` | 自己寫的 skill，依用途分成 `docs/`、`dev/`、`personal/`；從上游複製的放在 `third-party/`；用 plugin 或安裝程式裝的不在 repo 裡，清單見 [skills/external.md](skills/external.md)。總覽見 [skills/README.md](skills/README.md) |
| `deploy.sh` | 把 rules 和 skills 以 symlink 部署到三個 Agent |

## 🔗 部署方式

### 部署位置

| 類型 | Claude Code | Codex | Antigravity（IDE、app、`agy` CLI） |
| ---- | ---- | ---- | ---- |
| 全域入口（`rules/global-rules.md`） | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `~/.gemini/GEMINI.md` |
| 其他規則（`rules/` 裡其餘的 `.md`，逐檔，不含分類） | `~/.claude/rules/` | `~/.codex/rules/` | `~/.gemini/config/rules/` |
| Skills（`skills/<分類>/<名稱>/`，逐資料夾，不含分類） | `~/.claude/skills/` | `~/.agents/skills/` | `~/.gemini/config/skills/` |

- **Skill 整個資料夾連過去**，而不是只連 `SKILL.md`：Codex 會略過本身是 symlink 的 `SKILL.md`，而且這樣才能和各 Agent 既有的 skills（gstack、plugins）並存在同一個目錄。
- **Codex 的 skills 只放 `~/.agents/skills/`**：這是官方的個人 skills 位置。Codex 仍會掃描舊的 `~/.codex/skills/`，兩邊都放同一個 skill 會在清單裡出現兩次，所以部署不寫那裡。這個目錄也放著 `npx skills add -g` 裝的本體（例如 agent-browser），部署只動本 repo 的名稱，整理時不要整個刪掉，見 [skills/external.md](skills/external.md)。
- **Codex 不會自動載入 `~/.codex/rules/` 的規則**：它只讀全域入口 `~/.codex/AGENTS.md`，是入口裡的指示讓它在需要時去讀那裡的 `.md`。
- **Antigravity 的入口和其他設定不在同一層**：全域入口是 `~/.gemini/GEMINI.md`，其餘規則和 skills 在 `~/.gemini/config/`。IDE、app 和 `agy` CLI 都讀這兩處。
- **Antigravity 的 skills 不放 `~/.gemini/antigravity-cli/skills/`**：官網把它列為 CLI 的全域 skills 位置，但 `agy` 1.3.4 實測不讀它，只讀 `~/.gemini/config/skills/`。
- **只動本 repo 擁有的名稱**：同名的舊連結直接換掉；同名的真實檔案或資料夾不會動，腳本會印出路徑並以錯誤結束，自己移走或刪掉後再重跑。來源已從本 repo 刪除或改名的舊連結會自動移除。

### 不屬於本 repo、不要刪的目錄

部署不會寫入這些目錄，但裡面放的是別的工具的東西，刪掉會讓它們失效：

| 目錄 | 裡面是什麼 |
| ---- | ---- |
| `~/.claude/plugins/` | Claude Code 安裝的 plugin，例如 superpowers、ponytail |
| `~/.gemini/config/plugins/` | Antigravity 安裝的 plugin（`agy plugin install`），例如 superpowers、ponytail |
| `~/.codex/skills/` | Codex 內建的 `.system/`，以及 gstack 安裝給 Codex 的 `gstack-*` |
| `~/.gemini/antigravity-cli/` | `agy` CLI 的對話、狀態、權限設定 `settings.json`；`skills/` 是 gstack 安裝給 Antigravity 的本體，`~/.gemini/config/skills/` 裡的 `gstack-*` 都連到這裡 |
| `~/.gemini/antigravity-ide/` | IDE 的對話、狀態，以及內建 skills（`builtin/`） |
| `~/.gemini/antigravity/` | 2.0 app 的對話與狀態 |

## 🔄 日常維護

- **改 skill 內容**：存檔即生效；Claude Code 會在對話中即時讀到新版。
- **改 rules 或全域入口**：檔案立即更新，但要開新對話才會載入。
- **新增、刪除、改名 rule 或 skill，或換分類**：重跑 `./deploy.sh`，隨時可以重跑。
- **`gstack upgrade` 之後**：gstack 只更新 `~/.gemini/antigravity-cli/skills/`，不會在 `~/.gemini/config/skills/` 補連結。多出新的 `gstack-*` 時要手動補 symlink，否則 Antigravity 看不到。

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

## 📚 Reference

- [Agent Skills 規格](https://agentskills.io/specification)
- [Agent Skills Marketplace](https://skillsmp.com/)
- [Claude Code Docs: Skills](https://code.claude.com/docs/en/skills)
- [Claude Code Docs: Memory 與 rules](https://code.claude.com/docs/en/memory)
- [Codex Docs: Skills](https://learn.chatgpt.com/docs/build-skills)
- [Codex Docs: AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Antigravity Docs: Skills](https://antigravity.google/docs/skills)
- [Antigravity Docs: Rules](https://antigravity.google/docs/rules)
- [Antigravity Docs: Workflows to skills migration](https://antigravity.google/docs/migration/workflows-to-skills)
