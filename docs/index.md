# AI Metadata 文件說明

> [!NOTE]
> 本文件最後更新日期：2026-10-14。涵蓋本 repo 部署的三個 Agent：Claude Code、Codex、Antigravity。各工具功能會隨版本變動，請以官方文件為準。

## 三種文件

| 文件 | 扮演角色 | 載入時機 | 說明 |
| ---- | ---- | ---- | ---- |
| [AGENTS.md](./agents.md) | 專案說明書 | 每輪 | 告訴 Agent：這是什麼專案、怎麼建置測試、有什麼慣例 |
| [Rules](./rules.md) | 共同規範 | 每輪，或符合條件時 | 程式碼風格、限制條件 |
| [SKILL.md](./skill.md) | 能力或流程 | Agent 判斷任務相關時 | 一項特定能力，或一段照順序執行的流程 |

> 💡 **一句話記住**：AGENTS = 專案背景、Rules = 規範、SKILL = 能力與流程

## 各 Agent 讀哪些檔案

| 工具 | 類型 | 專案內（repo 裡） | 全域（家目錄） |
| ---- | ---- | ---- | ---- |
| **Claude Code** | 入口檔 | `CLAUDE.md`；沒有時改讀 `AGENTS.md` | `~/.claude/CLAUDE.md` |
| | 模組化規則 | `.claude/rules/` | `~/.claude/rules/` |
| | Skills | `.claude/skills/` | `~/.claude/skills/` |
| **Codex** | 入口檔 | `AGENTS.md` | `~/.codex/AGENTS.md` |
| | 模組化規則 | — | — |
| | Skills | `.agents/skills/` | `~/.agents/skills/` |
| **Antigravity** | 入口檔 | `GEMINI.md`、`AGENTS.md` | `~/.gemini/GEMINI.md`、`~/.gemini/AGENTS.md` |
| | 模組化規則 | `.agents/rules/` | `~/.gemini/config/rules/` |
| | Skills | `.agents/skills/` | `~/.gemini/config/skills/` |

- **Codex 和 Antigravity 在專案內共用 `.agents/skills/`**：放一份，兩個都讀得到。
- **Antigravity 的入口檔在 `~/.gemini/`，其他設定在 `~/.gemini/config/`**：兩層不同，不是寫錯。
- **Claude Code 只在沒有 `CLAUDE.md` 時讀 `AGENTS.md`**：細節見 [AGENTS.md 說明](./agents.md)。
- **入口檔是合併，不是覆蓋**：全域和專案內各層的入口檔都會載入，越具體的排在越後面。但衝突時的處理不同：Codex 明確以靠近工作目錄的為準；Claude Code 官方文件寫「可能任選其一」。所以不要讓兩層規則互相矛盾，不要指望後面的會蓋過前面的。

## 推薦做法

1. **每個專案放一份 `AGENTS.md`**：Codex 和 Antigravity 直接讀。Claude Code 要 v2.1.277 以上、且專案沒有 `CLAUDE.md` 才會讀；保險的做法是放一份只有 `@AGENTS.md` 一行的 `CLAUDE.md`，舊版也讀得到。
2. **保持簡潔**：入口檔每輪都載入，寫的每一行都佔 context。長的規範放模組化規則或 skill，需要時才讀。
3. **使用標準格式**：skill 寫 `name`、`description` frontmatter；Antigravity 的模組化規則必須有 `trigger`；Claude Code 的規則 frontmatter 只認 `paths`，其他欄位忽略；入口檔是純 Markdown，不寫 frontmatter。
4. **納入版本控制**，專案架構改變時同步更新。

## 避免的事

1. **不要每個小功能都做成 skill**：skill 太多，Agent 反而選不準。
2. **不要重複定義**：同一條規範只寫在一個地方，例如規範放 rules，`AGENTS.md` 就不要再寫一次。
3. **不要放敏感資訊**：API key、密碼不能出現在這些檔案裡。
4. **不要假設 Agent 知道一切**：期望和限制要明確寫出來。
