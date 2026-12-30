# 🤖 Agent Library：我的 AI 開發工作流

我每天用 Claude Code、Codex 和 Antigravity 開發時，讓它們照同一套方式做事的規則和 skill。

小事直接做，大事先談清楚再動手，commit 前一定經過我確認。

## 💡 為什麼需要

我用這套規則處理四個常遇到的問題：

- **小事也跑完整流程**：依風險把任務分成 S、M、L，流程跟著等級走。
- **沒問清楚就動手**：先問完，方案經我核准才改。
- **工具功能重疊**：規劃、審查、提問每套工具都有一份，所以每個動作只指定一個 skill。
- **三個 Agent 各做各的**：共用同一份檔案，改一次三邊都生效。

## 🚀 安裝

需要 macOS 或 Linux，以及 `bash`。

1. 下載並部署。之後 Agent 讀的就是這個資料夾，不要刪掉或搬走：

    ```bash
    git clone https://github.com/kaka-lin/agent-library.git
    cd agent-library
    ./deploy.sh
    ```

2. 安裝工作流用到的外部工具，例如 superpowers、ponytail 和 gstack，指令見[外部安裝的 Skills](skills/external.md)。沒裝的，Agent 會照規則手動完成同一個動作。
3. 開一個新對話，規則只在開對話時載入。

有些 skill 需要憑證，例如 `publish-md-to-confluence` 要把資料夾裡的 `.env.example` 複製成 `.env` 再填值，見各 skill 的 `SKILL.md`。

`deploy.sh` 不會覆蓋你原有的檔案：同名的真實檔案或資料夾會保留，並印出路徑讓你自己處理；同名的 symlink 則直接換掉。會寫到哪些位置，見[部署說明](docs/deploy.md)。

這些規則照我的習慣寫，想用的話建議先 fork，再改成你自己的做法。

## 🧭 工作流

Agent 接到任務會先判斷等級，再決定要跑多少流程：

- **S 小**（錯字、文件、改名）：直接改，做基本檢查。
- **M 中**（單一模組的行為或 bug）：問清楚、方案經我核准，再實作、驗證、審查。
- **L 大**（新功能、跨模組、認證或機敏資料）：先寫設計文件和執行計畫，各核准一次再實作、驗證、審查。

完整步驟見[工作流政策](rules/workflow-policy.md)，為什麼這樣設計見[設計依據](docs/workflow-policy.md)。

## 🧰 裡面有什麼

### 規則

| 分類 | 內容 |
| --- | --- |
| 每次對話都載入 | 全域入口、工作流政策 |
| [`python/`](rules/python/) | Python 的寫法和架構 |
| [`docs/`](rules/docs/) | Markdown、API 文件、架構文件和流程圖的寫法 |

每份規則的用途和新增方式，見 [Agent Rules](rules/README.md)。

### Skill

| 分類 | 內容 |
| --- | --- |
| [`docs/`](skills/docs/) | 把討論整理成文件、寫技術報告、轉成 HTML、發布到 Confluence |
| [`dev/`](skills/dev/) | 寫 commit message |
| [`personal/`](skills/personal/) | 寫週報、自評和論文筆記 |
| [`third-party/`](skills/third-party/) | 從 [mattpocock/skills](https://github.com/mattpocock/skills) 複製並調整的提問、審查和 PR 描述 |

每個 skill 的用途、呼叫和新增方式，見 [Agent Skills](skills/README.md)。

## 🔄 日常維護

- **改 skill 內容**：存檔即生效，Claude Code 會在對話中即時讀到新版。
- **改規則**：存檔後開新對話才會載入。
- **新增、刪除、改名或換分類**：重跑 `./deploy.sh`，隨時可以重跑。
- **更新 plugin**：各 Agent 做法不同，Antigravity 更新後還要重做手動步驟，見[更新 plugin](skills/external.md#更新-plugin)。

想了解 AGENTS.md、Rules 和 SKILL.md 在三個 Agent 裡的差別，見 [AI Metadata 文件說明](docs/index.md)。
