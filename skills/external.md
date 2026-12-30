# 外部安裝的 Skills

這裡列的工具不放在本 repo，也不經過 `deploy.sh`，由各 Agent 自己的 plugin 機制或工具自己的安裝程式安裝。換電腦時照這份清單重裝。

和另外兩類的分法：

- **自己寫的**：放在 `skills/<分類>/<名稱>/`，由 `deploy.sh` 部署。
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

`workflow-policy.md` 規定每個動作該用哪個 skill，各工具重疊的功能以那份對照表為準。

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

- **Antigravity**：裝完要再做[手動步驟](#antigravity-的手動步驟)。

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

- **Antigravity**：沒有 hook，`/ponytail` 切換的等級不會保留。裝完要再做[手動步驟](#antigravity-的手動步驟)。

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
- **Antigravity 的限制**：`--host agy` 只寫 `~/.gemini/antigravity-cli/skills/`，Antigravity app 和 IDE 讀的 `~/.gemini/config/skills/` 要手動補 symlink，見[部署說明](../docs/deploy.md#-gstack-upgrade-之後)。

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

Claude Code 和 Antigravity 手動更新，想更新時才跑：

| Agent | 會自動更新嗎 | 手動更新的指令 |
| ---- | ---- | ---- |
| Claude Code | 不會；第三方 marketplace 預設關閉，本機刻意不開 | `claude plugin marketplace update`，再 `claude plugin update <名稱>@<marketplace>` |
| Codex | 會，啟動時更新 | `codex plugin marketplace upgrade` |
| Antigravity | 不會 | 重跑 `agy plugin install <網址>`，superpowers 和 ponytail 要再做一次下面的手動步驟 |

- **三個 Agent 的版本可能不同**：Codex 會先拿到新版。看目前版本用 `claude plugin list`、`agy plugin list`；Codex 看 `~/.codex/plugins/cache/<marketplace>/<名稱>/` 底下的資料夾名稱。
- **更新後開新對話才生效**。
- **Claude Code 要改成自動更新時**：輸入 `/plugin`，到 Marketplaces 分頁選來源，再選 Enable auto-update。代價是第三方的改動，包括每次對話都執行的 hook，會沒看過就直接生效。

### Antigravity 的手動步驟

Antigravity 不執行 plugin 的 hook，所以 superpowers 和 ponytail 每次對話都要套用的內容，要自己複製成 `always_on` 規則。每次安裝或更新 plugin 後都要重做，漏了不會報錯，只會停在舊內容或沒有作用。

```bash
P=~/.gemini/config/plugins
R=~/.gemini/config/rules
always_on() { printf -- '---\nname: %s\ndescription: %s\ntrigger: always_on\n---\n\n' "$1" "$2"; }

{ always_on using-superpowers "How to find and use superpowers skills"
  cat "$P/superpowers/skills/using-superpowers/SKILL.md"; } > "$R/superpowers.md"
{ always_on ponytail "Lazy senior dev mode, always on"
  cat "$P/ponytail/AGENTS.md"; } > "$R/ponytail.md"

echo '{"name": "superpowers"}' > "$P/superpowers/plugin.json"
```

- **`ponytail.md`**：必要。官方的 Antigravity 安裝說明也要求自己複製 `AGENTS.md`。
- **`superpowers.md`**：可有可無，目前保留。superpowers 7.0.0 起會靠 skill 描述自動啟動。2026-12-30 用 `agy` 1.6.5 實測，要求修測試時載入 `systematic-debugging` 的次數，有這份規則是 9 次中 8 次，沒有是 7 次中 5 次；次數太少，看不出確定的差別。
- **`plugin.json`**：Antigravity IDE 靠它認出 plugin。ponytail 的根目錄自帶一份，superpowers 沒有。

這兩份規則是從 plugin 產生的，不放進本 repo，`deploy.sh` 也不會動它們。

## 新增外部工具

1. 照上游 README 在需要的 Agent 各裝一次。上游沒有替某個 Agent 打包時，表格寫「不支援」或「不裝」並註明原因，不要自己複製過去；真的需要再改放 `third-party/`。
2. 在[目前安裝](#目前安裝)加一列，在[安裝與更新](#安裝與更新)加一節，寫實際用的指令。
3. 功能和既有 skill 重疊時，到 `rules/workflow-policy.md` 的對照表決定由哪一個負責。

[superpowers]: https://github.com/obra/superpowers
[ponytail]: https://github.com/DietrichGebert/ponytail
[official]: https://github.com/anthropics/claude-plugins-official
[gstack]: https://github.com/garrytan/gstack
[agent-browser]: https://github.com/vercel-labs/agent-browser
[diagram-design]: https://github.com/cathrynlavery/diagram-design
