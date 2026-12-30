# 📏 Agent Rules

本目錄的規則部署後由 Claude Code、Codex、Antigravity 共用。Rules 是什麼、各 Agent 怎麼載入，見 [docs/rules.md](../docs/rules.md)；部署到哪裡，見[根目錄 README](../README.md#部署位置)。

## 分類

最外層放每次對話都載入的，資料夾放用到才讀的。分類只方便在 repo 裡找，部署時會攤平，因為 Antigravity 只掃 `rules/` 第一層。

| 類型 | 檔案 | 說明 |
| ---- | ---- | ---- |
| 入口 | `global-rules.md` | 每個 Agent 每輪都載入，告訴它其他規則在哪、何時要讀 |
| 流程 | `workflow-policy.md` | 依需求清楚程度與任務等級決定要問多少、跑多少流程；設計依據見 [docs/workflow-policy.md](../docs/workflow-policy.md) |
| Python | `python/python-code-style.md`、`python/python-architecture.md` | 寫 Python 前兩份都要讀 |
| Markdown | `docs/markdown-code-style.md` | Markdown 撰寫樣式與排版準則 |
| API 文件 | `docs/api-doc-style.md` | `API_REFERENCE.md`、`THIRD_PARTY_APIS.md` 的寫法 |
| 架構文件 | `docs/architecture-doc-style.md` | `ARCHITECTURE.md` 放哪裡（一個程式一份，或服務地圖加每個功能一份）、程式導覽的寫法；規格書那段待補 |
| 流程圖 | `docs/diagram-style.md` | 文件裡的流程圖：要標出什麼、用哪個工具、檔名與匯出 |

## 本 repo 的設定

- **`global-rules.md` 沒有 frontmatter**：它是各 Agent 的入口檔，入口檔是純 Markdown。
- **其他規則都設 `trigger: model_decision` 加 `paths`**：前者讓 Antigravity 平常只注入路徑和描述，後者讓 Claude Code 處理符合的檔案時才載入。
- **`workflow-policy.md` 刻意不加 `paths`**：每個任務都用得到，所以 Claude Code 每次開對話都載入。
- **修改後要開新對話才生效**：檔案透過 symlink 立即更新，但各 Agent 只在開對話時載入規則。

## 控制數量

規則越多，越容易互相矛盾，Agent 也越難全部遵守。

- **能用 lint、格式化工具或腳本檢查的，不寫成規則**。
- **預設要設 `paths`**，用到才載入。最外層只放 `global-rules.md` 和 `workflow-policy.md`；要增加每次都載入的規則，先說明理由。
- **只有單一專案用得到的**，放那個專案自己的 `rules/`。

## 如何新增 Rule

1. 建立 `<分類>/<name>.md`，檔名使用 kebab-case（例如 `typescript/typescript-code-style.md`），不能和其他分類的規則重複。引用其他規則時只引用同一分類的，部署攤平後連結才有效。
2. frontmatter 填 `name`、`description`、`trigger: model_decision` 和 `paths`。`description` 含冒號時要加引號，否則 YAML 解析失敗，Antigravity 會靜默丟掉整份規則。
3. 檔案控制在 24,000 bytes 以內，超過會被 Antigravity 截斷（其他限制見 [docs/rules.md](../docs/rules.md#-antigravity-的模組化規則)）。
4. 清楚描述規則的適用範圍與具體限制條件。**保持通用**：用中性的例子說明，不寫自己組織的 repo、服務或領域名詞；和特定專案有關的內容寫在那個專案的 repo。
5. 在 `global-rules.md` 的「Which Rule to Read」表格加一列，寫明什麼任務要讀它，Agent 才會去讀。
6. 重跑 `./deploy.sh`。
