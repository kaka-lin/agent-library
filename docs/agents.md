# AGENTS.md 說明

## 📌 用途

AGENTS.md 是整個專案的 **AI 專案說明書（AI-oriented README）**，讓 Agent 在你的 repo 裡「不迷路」：

- 專案架構
- 建置、測試、lint 指令
- 程式碼風格與慣例
- 提交與 PR 規範

| 工具 | 讀法 |
| ---- | ---- |
| **Codex** | 專案內從 repo 根目錄到工作目錄的每一層；全域 `~/.codex/AGENTS.md`（`AGENTS.override.md` 優先） |
| **Antigravity** | 專案內各層；全域 `~/.gemini/AGENTS.md`，和 `GEMINI.md` 同等 |
| **Claude Code** | v2.1.277 起，工作目錄和上層都沒有 `CLAUDE.md` 時才讀；有 `CLAUDE.md` 時在裡面用 `@AGENTS.md` 引用。不讀 `AGENTS.override.md` |

## AGENTS.md 規範

[agents.md](https://agents.md/) 的核心精神是「讓機器讀的 README」：

- **純 Markdown，不寫 frontmatter**：Antigravity 明確不支援 `AGENTS.md` 的 frontmatter，寫了也沒有用。
- **一級標題寫專案名稱**，下面用二級標題分段。
- **保持簡短**：每輪都整份載入。Codex 專案內各層的 `AGENTS.md` 合計上限 32 KiB（`project_doc_max_bytes`），超過的部分直接截斷，可能截在檔案中間；全域的 `~/.codex/AGENTS.md` 不計入。

### 範例 1：最簡版

適合小型專案或快速上手：

```markdown
# My Project

## 專案概述（Overview）

這是一個使用 Python + FastAPI 的後端服務。

## 建置與執行（Build & Run）

- 安裝依賴：`pip install -r requirements.txt`
- 啟動服務：`uvicorn main:app --reload`
- 執行測試：`pytest`
- 程式碼檢查：`ruff check .`

## 程式碼風格（Code Style）

- 遵循 PEP 8
- 使用 type hints
- 使用 Conventional Commits
```

### 範例 2：完整版（Template）

適合大型專案或團隊協作：

```markdown
# <專案名稱>

## 專案概述（Project Overview）

描述專案核心目標、主要程式語言與技術架構。

## 開發環境提示（Dev Environment Tips）

- 使用 `pyenv` 或 `nvm` 管理語言版本
- 專案使用 `poetry` / `pnpm` 管理依賴
- 設定檔位於 `.env.example`，複製為 `.env` 後填入值

## 建置與測試指令（Build & Test Commands）

- 安裝依賴：`poetry install` 或 `pnpm install`
- 啟動開發：`pnpm dev` 或 `uvicorn main:app --reload`
- 執行測試：`pnpm test` 或 `pytest`
- 程式碼檢查：`pnpm lint` 或 `ruff check .`
- 型別檢查：`pnpm typecheck` 或 `mypy .`

## 測試說明（Testing Instructions）

- 測試設定檔位於 `pytest.ini` 或 `vitest.config.ts`
- 執行單一測試：`pytest -k "test_name"` 或 `pnpm vitest run -t "test name"`
- 提交前確保所有測試通過
- 修改程式碼時，同步更新相關測試

## 程式碼風格指南（Code Style Guidelines）

- 遵循專案的 Style Guide（PEP 8 / Airbnb / Google）
- 命名慣例：變數 `snake_case`、類別 `PascalCase`、常數 `UPPER_SNAKE_CASE`
- 使用 Prettier / Black 自動格式化

## PR 規範（PR Instructions）

- 標題格式：`[模組名稱] 簡短描述`
- 提交前執行 `pnpm lint && pnpm test`
- PR 需通過 CI 檢查後才能合併
- 重大變更需更新 README 或相關文件

## 安全性注意事項（Security Considerations）

- 不要在程式碼中硬編碼密鑰或憑證
- 使用環境變數管理敏感資訊
- 避免使用 `eval()` 或動態執行未知程式碼
- 處理使用者輸入時進行驗證與消毒
```

## 📚 參考來源

- 官方規範：[https://agents.md/](https://agents.md/)
