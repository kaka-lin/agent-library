# 外部安裝的 Skills

這裡列的工具不放在本 repo，也不經過 `deploy.sh`，由各 Agent 自己的 plugin 機制或工具自己的安裝程式安裝。換電腦時照這份清單重裝。

和另外兩類的分法：

- **自己寫的**：放在 `skills/<名稱>/`，由 `deploy.sh` 部署。
- **從上游複製的**：只有 skill 本體，上游沒有替三個 Agent 打包，或需要修改才能跨 Agent 用，就複製進 [`third-party/`](third-party/README.md)，同樣由 `deploy.sh` 部署。
- **外部安裝的**：上游有提供各 Agent 的安裝方式，或附帶 slash 指令、hook、腳本這類複製不過來的東西，就照上游的方式在每個 Agent 各裝一次，記在這份清單。

`~/.agents/skills/` 同時放著兩種東西：`deploy.sh` 部署給 Codex 的 symlink，以及 `npx skills add -g` 裝的本體，例如 agent-browser。整理時只刪單一項目，不要整個目錄刪掉。

## 目前安裝

| 名稱 | 來源 | 用途 | Claude Code | Codex | Antigravity |
| ---- | ---- | ---- | ---- | ---- | ---- |
| superpowers | [obra/superpowers][superpowers] | 規劃、TDD、除錯等開發流程 | plugin | plugin | plugin |
| ponytail | [DietrichGebert/ponytail][ponytail] | 用最少的程式碼解決問題，附審查指令 | plugin | plugin | plugin |
| code-review | [anthropics/claude-plugins-official][official] | Claude Code 的 PR 審查指令 | plugin | 不支援 | 不支援 |
| gstack | [garrytan/gstack][gstack] | 審查、QA、瀏覽器、出貨等一整套 skill | 安裝程式 | 安裝程式 | 安裝程式（只有 `agy` CLI） |
| agent-browser | [vercel-labs/agent-browser][agent-browser] | 讓 Agent 操作瀏覽器的 CLI | npm＋`npx skills -g`（symlink） | 同一份，直接讀 `~/.agents/skills/` | 手動 symlink |
| diagram-design | [cathrynlavery/diagram-design][diagram-design] | 畫給 PM、主管看的流程圖，匯出 SVG、PNG | plugin | plugin | 不裝：沒有原生安裝方式，只拿得到 skill 本體 |

`tooling-policy.md` 規定每個動作該用哪個 skill，各工具重疊的功能以那份對照表為準。

## 安裝與更新

Claude Code 的 `/plugin` 指令在 Claude Code 對話裡執行；`claude plugin`、`codex plugin`、`agy plugin` 在終端機執行。

### superpowers

- **Claude Code**：

  ```text
  /plugin marketplace add obra/superpowers-marketplace
  /plugin install superpowers@superpowers-marketplace
  ```

- **Codex**：本機用的是上游 repo 本身當 marketplace。上游 README 改建議從 Codex 官方 marketplace 安裝（在 Codex 裡開 `/plugins` 搜尋 superpowers）。

  ```bash
  codex plugin marketplace add obra/superpowers
  codex plugin add superpowers@superpowers-dev
  ```

- **Antigravity**：重跑同一行就是更新。

  ```bash
  agy plugin install https://github.com/obra/superpowers
  ```

### ponytail

- **Claude Code**：

  ```text
  /plugin marketplace add DietrichGebert/ponytail
  /plugin install ponytail@ponytail
  ```

- **Codex**：裝完在 Codex 開 `/hooks`，信任它的兩個 lifecycle hook，再開新對話。

  ```bash
  codex plugin marketplace add DietrichGebert/ponytail
  codex plugin add ponytail@ponytail
  ```

- **Antigravity**：沒有 hook，`/ponytail` 切換的等級不會保留。

  ```bash
  agy plugin install https://github.com/DietrichGebert/ponytail
  ```

### code-review

官方 marketplace 預設就有，不用另外加：

```text
/plugin install code-review@claude-plugins-official
```

### gstack

一次 clone，再用 `--host` 指定要裝給哪些 Agent。需要 [Bun](https://bun.sh/)。

```bash
git clone --single-branch --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack
cd ~/.claude/skills/gstack
./setup --host claude
./setup --host codex
./setup --host agy
```

- **更新**：在 Claude Code 執行 `/gstack-upgrade`，會一起更新所有裝過的 Agent。
- **Antigravity 的限制**：`--host agy` 只寫 `~/.gemini/antigravity-cli/skills/`，Antigravity app 和 IDE 讀的 `~/.gemini/config/skills/` 要手動補 symlink，見[根目錄 README 的日常維護](../README.md#-日常維護)。

### agent-browser

CLI 和 skill 分開裝。

- **CLI**：用 npm 全域安裝，再下載瀏覽器。更新用 `agent-browser upgrade`。

  ```bash
  npm i -g agent-browser
  agent-browser install
  ```

- **skill**：用 Vercel 的 skills CLI 全域安裝，依據是 `~/.agents/.skill-lock.json` 的紀錄。本體放在 `~/.agents/skills/agent-browser/`，Codex 直接讀這裡，Claude Code 由 skills CLI 自動建 symlink。更新用 `npx skills update -g agent-browser`。`SKILL.md` 只是入口，實際用法由 `agent-browser skills get core` 從 CLI 印出，所以版本永遠和 CLI 一致。

  ```bash
  npx skills add vercel-labs/agent-browser -g
  ```

- **Antigravity**：skills CLI 不會建這條，要手動補 symlink。

  ```bash
  ln -s ~/.agents/skills/agent-browser ~/.gemini/config/skills/agent-browser
  ```

### diagram-design

- **Claude Code**：

  ```text
  /plugin marketplace add cathrynlavery/diagram-design
  /plugin install diagram-design@diagram-design
  ```

- **Codex**：Codex 啟動時會自動更新 marketplace。

  ```bash
  codex plugin marketplace add cathrynlavery/diagram-design
  codex plugin add diagram-design@diagram-design
  ```

- **匯出**：`/diagram-design:export-diagram <html 檔>`，加 `--svg-only` 或 `--png-only`。SVG 只需要 python3；PNG、PDF 要 Python 的 Playwright 加它的 Chromium，plugin 不會自動裝，要自己跑：

  ```bash
  pip install playwright
  playwright install chromium
  ```

  本機裝在 conda 環境 `py311`。匯出會先試 `python3` 再試 `python`，用第一個 import 得到 Playwright 的。

### 更新 plugin

| Agent | 指令 |
| ---- | ---- |
| Claude Code | `claude plugin marketplace update`，再 `claude plugin update <名稱>@<marketplace>` |
| Codex | `codex plugin marketplace upgrade` |
| Antigravity | 重跑 `agy plugin install <網址>` |

## 新增外部工具

1. 照上游 README 在需要的 Agent 各裝一次。上游沒有替某個 Agent 打包時，表格寫「不支援」或「不裝」並註明原因，不要自己複製過去；真的需要再改放 `third-party/`。
2. 在[目前安裝](#目前安裝)加一列，在[安裝與更新](#安裝與更新)加一節，寫實際用的指令。
3. 功能和既有 skill 重疊時，到 `rules/tooling-policy.md` 的對照表決定由哪一個負責。

[superpowers]: https://github.com/obra/superpowers
[ponytail]: https://github.com/DietrichGebert/ponytail
[official]: https://github.com/anthropics/claude-plugins-official
[gstack]: https://github.com/garrytan/gstack
[agent-browser]: https://github.com/vercel-labs/agent-browser
[diagram-design]: https://github.com/cathrynlavery/diagram-design
