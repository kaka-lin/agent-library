# SKILL.md 說明

## 📌 用途

Skill 是 **可重複使用的能力模組**：一個資料夾，核心是 `SKILL.md`，可附帶腳本、參考文件與範本。它可以是依情境靈活運用的準則，也可以是照順序執行的流程（見[流程型 skill](#流程型-skill取代-workflow)）。

Agent 採**漸進載入**：啟動時只讀每個 skill 的 `name` 與 `description`（規格估計每個約 100 tokens），判斷任務相關時才讀整份 `SKILL.md`，附檔則在需要時才讀。所以 skill 再多也不會佔滿 context，但 `description` 寫不好，Agent 就不會想到要用它。

## 📂 檔案位置

各 Agent 的 skills 目錄見[總表](./index.md#各-agent-讀哪些檔案)。每個 skill 是 `<skills 目錄>/<名稱>/SKILL.md`。本 repo 的 skills 怎麼部署到這些位置，見[部署說明](./deploy.md)。

## SKILL.md 規範

依 [Agent Skills 規格](https://agentskills.io/specification)，`SKILL.md` 由 **YAML frontmatter** 加 **Markdown 本文** 組成。

### Frontmatter 欄位

| 欄位 | 必填 | 限制 |
| ---- | :---: | ---- |
| `name` | ✅ | 最多 64 字元；只能用小寫字母、數字、連字號；不能以連字號開頭或結尾，不能連續兩個連字號；**必須和資料夾同名** |
| `description` | ✅ | 1–1024 字元；同時寫「做什麼」和「什麼時候用」，放進使用者可能說的關鍵字 |
| `license` | ❌ | 授權名稱，或指向附帶的授權檔 |
| `compatibility` | ❌ | 最多 500 字元；只在有特定環境需求時寫（例如需要 git、docker、網路） |
| `metadata` | ❌ | 字串對字串的對照表，放規格沒定義的資訊（例如 `author`、`version`） |
| `allowed-tools` | ❌ | 預先核准的工具，以空白分隔（實驗性，各 Agent 支援程度不一） |

「只能由使用者手動呼叫、Agent 不會自己用」這件事，規格沒有定義，各工具的寫法不同：

- **Claude Code**：frontmatter 加 `disable-model-invocation: true`。
- **Codex**：在 skill 資料夾放 `agents/openai.yaml`，設 `policy.allow_implicit_invocation: false`。
- **Antigravity**：沒有文件說明；實測設了 `disable-model-invocation: true` 的 skill 不會出現在模型的清單裡。

兩種寫法可以同時放，各工具只讀自己認得的那個。

### 本文與附檔

本文沒有格式限制，建議包含：

- 依序的操作步驟
- 輸入與輸出的範例
- 常見的邊界情況

規格的建議上限是 `SKILL.md` 在 500 行以內、本文約 5,000 tokens 以內。超過時把細節拆到附檔，並從 `SKILL.md` 以相對路徑引用，只引用一層，不要層層串接：

```text
<名稱>/
  SKILL.md
  scripts/       # 可執行的腳本
  references/    # 需要時才讀的參考文件
  assets/        # 範本、圖片、資料檔
```

### 範例

```markdown
---
name: code-review
description: Review code for bugs, performance and readability, and suggest concrete fixes. Use when the user asks to review, audit or check a piece of code.
---

# Code Review

1. 讀完被審查的程式碼，以及它呼叫和被呼叫的地方。
2. 依序檢查錯誤、效能、可讀性。
3. 每個問題寫出位置、原因與具體修法。
```

## 流程型 skill（取代 workflow）

以前「照固定順序做事」的流程會寫成獨立的 workflow。現在 Claude Code 和 Codex 都沒有這個類型，Antigravity 原生的 workflow 也在 **2026-10-19 起停用**，官方改用 skill（[遷移指南](https://antigravity.google/docs/migration/workflows-to-skills)）。所以流程一律寫成 skill，只是內容寫法不同：

- **步驟有順序就編號**，每步寫清楚要執行的指令與完成條件，不留給 Agent 自由發揮。
- **`description` 寫觸發時機**：各 Agent 依它決定何時列出或自動載入這個 skill。
- **呼叫其他流程時寫出名稱**，例如「先執行 `/test`」，Agent 會去讀那個 skill。

範例（`skills/production-release/SKILL.md`）：

```markdown
---
name: production-release
description: 驗證、建置、部署應用程式的完整流程。使用者要求發版或部署到 production 時使用。
---

# Production Release

1. 確認當前分支為 `main`，且 `git status` 沒有未提交的變更。
2. 執行 `/test`；失敗就停止。
3. 建置生產版本：`npm run build`。
4. 根據 commits 產生 changelog。
5. 等使用者確認後，推送到 `production` 分支。
```

## 📚 參考來源

- [Agent Skills 規格](https://agentskills.io/specification)
- [Claude Code：Skills](https://code.claude.com/docs/en/skills)
- [Codex：Skills](https://learn.chatgpt.com/docs/build-skills)
- [Antigravity：Skills](https://antigravity.google/docs/skills)
