# 🛠️ Agent Skills

每個 skill 是 `<分類>/<名稱>/` 資料夾，核心檔案為 `SKILL.md`；從上游複製的 skill 放在 `third-party/`。部署後 Claude Code、Codex、Antigravity 三個 Agent 共用。用 plugin 或安裝程式裝的工具不放在這裡，清單見 [external.md](external.md)。Skill 是什麼、怎麼寫，見 [docs/skill.md](../docs/skill.md)。

## 自己寫的 Skills

依用途分資料夾。分類只方便在 repo 裡找，部署時會攤平，呼叫名稱不含分類：

| 資料夾 | 放什麼 |
| ---- | ---- |
| `docs/` | 產生、轉換、發布文件 |
| `dev/` | 寫程式、分析、測試、commit |
| `personal/` | 週報、考核、論文筆記 |

| 分類 | Skill | 用途 |
| ---- | ---- | ---- |
| [`docs/`](docs/) | `to-doc` | 把 PM 規格、和 Agent 的討論、和 PM 或主管的討論整理成同一份給人看的文件（功能說明或比較型），從方案到上線持續更新，附使用流程圖 |
| [`docs/`](docs/) | `tech-report` | 讀整個 repo，產生或更新技術報告 |
| [`docs/`](docs/) | `doc-to-html` | 把 API 文件、架構文件、報告和方案的 Markdown 產生成 HTML 版本並驗證一致 |
| [`docs/`](docs/) | `publish-md-to-confluence` | 把 Markdown 發佈到 Confluence |
| [`dev/`](dev/) | `git-commit-helper` | 依準備 commit 的改動寫 Conventional Commits 訊息；`workflow-policy.md` 指定的寫法 |
| [`personal/`](personal/) | `generate-weekly-report` | 掃描 Git log 產出目標導向的週報，期間和格式沿用上一份 |
| [`personal/`](personal/) | `write-self-review` | 對照原定目標與 git 紀錄，寫考核表單的自評、下期目標和結語 |
| [`personal/`](personal/) | `generate-paper-notes` | 讀論文並產出 `README.md` 與 `paper_notes.md` |

## 呼叫方式

| 工具 | 自動載入 | 手動呼叫 |
| ---- | ---- | ---- |
| Claude Code | 依 `description` 判斷 | `/<名稱>` |
| Codex | 依 `description` 判斷 | `$<名稱>`，或 `/skills` 選取 |
| Antigravity | 依 `description` 判斷 | `/<名稱>` |

## 控制數量

Agent 從所有 skill 的名稱和描述裡挑，數量越多、描述越像，越容易選錯。

- **做過 2～3 次、步驟固定了才做成 skill**。
- **新增前先看能不能併進現有的**；和既有 skill 相近時，在 `description` 寫明什麼情況改用哪一個。
- **每季看一次使用紀錄**，沒用到的就刪，需要時從 git 找回來。

## 新增 Skill

1. 建立 `skills/<分類>/<名稱>/SKILL.md`。名稱不能和其他分類的 skill 重複，資料夾名稱和 frontmatter 的 `name` 必須相同。
2. frontmatter 填 `name` 與 `description`；`description` 同時寫「做什麼」和「什麼時候用」。
3. 腳本和它的測試放 `scripts/`，參考文件放 `references/`，模板、CSS、圖片放 `assets/`，從 `SKILL.md` 以相對路徑引用；用不到的資料夾不建。需要憑證時在 skill 根目錄放 `.env`（已被 gitignore），並附一份 `.env.example`。
4. 重跑 `./deploy.sh`。

從上游複製 skill 的步驟不同，見 [third-party/README.md](third-party/README.md#新增第三方-skill)。

## 從上游複製的 Skills

放在 `third-party/`，部署後的名稱和自己寫的一樣是資料夾名稱。來源、同步版本和更新方式見 [third-party/README.md](third-party/README.md)。

| Skill | 用途 |
| ---- | ---- |
| `mattpocock-grilling` | 一輪輪問清楚需求，每題附建議答案；`workflow-policy.md` 指定的「問清楚需求」工具 |
| `mattpocock-grill-me` | `mattpocock-grilling` 的手動入口，只在你輸入 `/mattpocock-grill-me` 時執行 |
| `mattpocock-code-review` | 從「照不照 repo 規範」和「有沒有照 spec 做到」兩方面審查 diff，各派一個 subagent 平行審 |
| `mattpocock-pr` | 寫 PR、MR 描述：用最小的圖示意改了什麼、附改動前後的證據、評估合併風險 |

## 外部安裝的 Skills

superpowers、ponytail、gstack、diagram-design 這類由各 Agent 的 plugin 機制或工具自己的安裝程式安裝，不放在本 repo，也不經過 `deploy.sh`。清單、各 Agent 的安裝指令和怎麼判斷該放哪一類，見 [external.md](external.md)。
