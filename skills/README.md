# 🛠️ Agent Skills

本目錄的每個子資料夾是一個 skill，核心檔案為 `SKILL.md`；從上游複製的 skill 另外放在 `third-party/`，部署後 Claude Code、Codex、Antigravity 三個 Agent 共用。用 plugin 或安裝程式裝的工具不放在這裡，清單見 [external.md](external.md)。Skill 是什麼、怎麼寫，見 [docs/skill.md](../docs/skill.md)。

## 自己寫的 Skills

依內容分兩類，差別見[下方](#兩類-skill準則型與流程型)：

| 類型 | Skill | 用途 |
| ---- | ---- | ---- |
| 準則型 | `analyzing-fastapi-projects` | 分析 FastAPI 專案架構的框架與重點 |
| 準則型 | `git-commit-helper` | 依 staged 變更寫 Conventional Commits 訊息 |
| 流程型 | `api-doc-html` | 把 API 文件的 Markdown 產生成 HTML 版本並驗證一致 |
| 流程型 | `generate-paper-notes` | 讀論文並產出 `README.md` 與 `paper_notes.md` |
| 流程型 | `generate-weekly-report` | 掃描 Git log 產出目標導向的週報 |
| 流程型 | `i18n-restructure-md` | 把 Markdown 文件重組成 `en/`、`zh-TW/` 雙語結構 |
| 流程型 | `memory-test` | Python 後端的記憶體洩漏測試流程 |
| 流程型 | `publish-md-to-confluence` | 把 Markdown 發佈到 Confluence |

## 兩類 Skill：準則型與流程型

格式和部署方式完全相同，差別在內容怎麼寫：

| 比較維度 | 🛠️ 準則型 | ⚡ 流程型 |
| :--- | :--- | :--- |
| **本質** | 提供**領域知識**、指導原則、最佳實踐 | 提供**固定順序**的執行步驟（SOP） |
| **Agent 的自由度** | **高**：依當下情境靈活運用 | **低**：照順序執行，不自由發揮 |
| **典型觸發** | Agent 依任務情境自動載入 | 你[主動呼叫](#呼叫方式) |
| **適用場景** | 「該遵守什麼原則與風格」 | 「下一步做什麼操作」 |

以前流程型會另外寫成 workflow，現在一律寫成 skill，原因見 [docs/skill.md](../docs/skill.md#流程型-skill取代-workflow)。

### 範例

- **幫忙寫 Git Commit Message** 👉 **準則型（`git-commit-helper`）**

  你希望 Agent 具備「好 commit 的專業知識」，自動分析並寫出符合規範的內容，而非照順序敲指令。

- **把做好的網站部署上去** 👉 **流程型（例如 `deploy-app`）**

  這件事容不得 Agent 發揮創意，順序錯了系統就會壞掉（先 build、再打包、再登入、再重啟）。

- **分析一個未知的 FastAPI 專案架構** 👉 **準則型（`analyzing-fastapi-projects`）**

  你希望 Agent 學會分析框架與重點，再依專案實際情況給出報告，而不是輸出固定格式。

## 呼叫方式

| 工具 | 自動載入 | 手動呼叫 |
| ---- | ---- | ---- |
| Claude Code | 依 `description` 判斷 | `/<名稱>` |
| Codex | 依 `description` 判斷 | `$<名稱>`，或 `/skills` 選取 |
| Antigravity | 依 `description` 判斷 | `/<名稱>` |

## 新增 Skill

1. 建立 `skills/<名稱>/SKILL.md`，資料夾名稱和 frontmatter 的 `name` 必須相同。
2. frontmatter 填 `name` 與 `description`；`description` 同時寫「做什麼」和「什麼時候用」。
3. 腳本、參考文件放在同一個資料夾裡，從 `SKILL.md` 以相對路徑引用。需要憑證時放 `.env`（已被 gitignore），並附一份 `.env.example`。
4. 重跑 `./deploy.sh`。

從上游複製 skill 的步驟不同，見 [third-party/README.md](third-party/README.md#新增第三方-skill)。

## 從上游複製的 Skills

放在 `third-party/`，部署後的名稱和自己寫的一樣是資料夾名稱。來源、同步版本和更新方式見 [third-party/README.md](third-party/README.md)。

| Skill | 用途 |
| ---- | ---- |
| `mattpocock-grilling` | 一輪輪問清楚需求，每題附建議答案；`tooling-policy.md` 指定的「問清楚需求」工具 |
| `mattpocock-grill-me` | `mattpocock-grilling` 的手動入口，只在你輸入 `/mattpocock-grill-me` 時執行 |
| `mattpocock-code-review` | 從「照不照 repo 規範」和「有沒有照 spec 做到」兩方面審查 diff，各派一個 subagent 平行審 |
| `mattpocock-pr` | 寫 PR、MR 描述：用最小的圖示意改了什麼、附改動前後的證據、評估合併風險 |

## 外部安裝的 Skills

superpowers、ponytail、gstack、diagram-design 這類由各 Agent 的 plugin 機制或工具自己的安裝程式安裝，不放在本 repo，也不經過 `deploy.sh`。清單、各 Agent 的安裝指令和怎麼判斷該放哪一類，見 [external.md](external.md)。
