# Rules 說明

## 📌 什麼是 Rules？

Rules 是手動定義的限制條件，引導 Agent 遵循你的使用情境、技術棧與程式碼風格。每條 rule 是一個 Markdown 檔案。

和 skill 的差別在載入時機：入口檔每輪都載入，模組化規則依各工具的設定在每輪或符合條件時載入；skill 則是 Agent 判斷任務相關才讀。

## 📂 檔案位置

各 Agent 讀哪些入口檔和規則目錄，見[總表](./index.md#各-agent-讀哪些檔案)。

規則分兩種：

- **入口檔**：`CLAUDE.md`、`AGENTS.md`、`GEMINI.md`。純 Markdown，每輪都整份載入。專案內的入口檔是從 repo 根目錄到工作目錄的每一層，和全域的合併使用。
- **模組化規則**：`rules/` 目錄裡的個別檔案。Claude Code 和 Antigravity 支援，但載入方式不同（見下方）；Codex 沒有這種機制，只能在 `AGENTS.md` 裡寫明何時去讀哪個檔案。

`~/.codex/rules/` 裡的 `*.rules` 是 Codex 的指令權限設定，跟這裡講的 Markdown 規則無關。

## 📝 Claude Code 的模組化規則

`~/.claude/rules/*.md` 與 `.claude/rules/*.md` 的 frontmatter 只認 `paths`，其他欄位一律忽略：

- **沒有 `paths`**：每次開對話都整份載入，不管任務是否相關。
- **有 `paths`**（例如 `paths: ["**/*.py"]`）：Claude 處理符合的檔案時才載入。

所以為 Antigravity 寫的 `trigger: model_decision` 對 Claude Code 沒有作用。全域的 `~/.claude/rules/` 可以是指向其他位置的 symlink，不需要額外核准。

## 📝 Antigravity 的模組化規則

`.agents/rules/*.md` 與 `~/.gemini/config/rules/*.md` 必須有 frontmatter，用 `trigger` 決定何時載入：

```yaml
---
trigger: glob
globs: "**/*.tsx"
description: React components must be functional and use hooks.
---
```

| `trigger` | 載入時機 | 必要欄位 |
| ---- | ---- | ---- |
| `always_on` | 每輪整份載入 | — |
| `model_decision` | 平常只注入路徑和描述，Agent 判斷需要時才讀全文 | `description` |
| `glob` | 處理符合 `globs` 的檔案時載入 | `globs` |
| `manual` | 在輸入框用 `@` 提到這條規則時才載入 | — |

官方文件寫明的限制：

- **沒有 frontmatter、或 `trigger` 值寫錯的檔案會被直接丟掉**，不報錯。值要用底線，例如 `always_on`，不是 `alwaysOn`。
- **單一規則檔超過 24,000 bytes 會被截斷**。
- **所有全域與 `always_on` 規則合計上限 20,000 tokens**，超過時最大的檔案會降級成只剩路徑和描述。
- **只掃 `rules/` 的第一層**，子資料夾裡的檔案要另外在 `.agents/rules.json` 登記。

規則檔可以用 `@[label](path)` 引用其他檔案，引用的內容會展開並計入 24,000 bytes（`agy` 1.3.4 實測，全域規則檔、相對路徑）。只寫 `@filename` 不會展開。

## 📚 參考來源

- [Claude Code：Memory 與 rules](https://code.claude.com/docs/en/memory)
- [Codex：AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Antigravity：Rules](https://antigravity.google/docs/rules)
