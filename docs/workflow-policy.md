# 工作流政策的設計依據

> [!NOTE]
> 本文件最後更新日期：2026-12-30。說明 [rules/workflow-policy.md](../rules/workflow-policy.md) 為什麼這樣設計。規則和流程以該檔為準，本文件不會被部署給 Agent。

## 📌 要解決的問題

裝了 superpowers、gstack、ponytail 這類工具後，會遇到三個問題：

- **小事也跑完整流程**：superpowers 預設每個任務都要 brainstorming、寫計畫、TDD、審查。[DataCamp 的教學][datacamp]也指出它在簡單任務上顯得笨重。
- **流程本身很花 token**：每次對話注入的內容就有約 3,315 tokens（[issue #1600][sp-1600]）；大型計畫檔會被反覆重讀，耗掉數萬 tokens（[issue #512][sp-512]）。
- **功能重疊**：規劃、審查、提問每套工具都有一份，沒有規定就會重複做，或每次用的不一樣。

所以政策只做兩件事：**依風險決定跑多少流程**，以及**每個動作只指定一個工具**。

## 🧭 為什麼這樣分級

- **依影響範圍，不依行數或檔案數。** 改名動到十個檔案仍是機械式修改；只改一個檔案的認證邏輯卻可能出大事。行數好算，但量不到風險。
- **S、M 拿不準選 M。** 只多一段設計和一次審查，卻能擋下沒問就改的錯。
- **M、L 拿不準也選 M。** L 要多跑設計文件和執行計畫，成本高；中途發現變大再升級就好。
- **碰到認證、機敏資料、刪除資料或 schema 時例外，直接選 L。** 這幾類出錯的代價遠大於多跑一輪流程。

## 🔄 為什麼流程是這幾步

### 問清楚：M 用 grilling，L 用 brainstorming

兩者都在動手前把需求問清楚，但產出不同：

| 比較 | `mattpocock-grilling` | superpowers `brainstorming` |
| --- | --- | --- |
| 做法 | 一輪問完目前能問的題目，每題附建議答案 | 釐清目標、對象與成功條件 |
| 產出 | 只有共識，不寫檔案 | 設計文件，接著交給 `writing-plans` |
| 成本 | 輕 | 中到高 |

有[比較文章][ryanuo]建議先 grilling 再 brainstorming。本政策不這樣做，因為同一批問題會被問兩次。

### 定方案：規格的篇幅跟著等級走

方案就是這次改動的規格。它的用途是動手前對齊，所以 M 寫在對話裡就夠，L 才需要文件。每次都寫完整規格，小改動會被文件拖慢。

### 驗收條件：先說好要證明什麼

只要求「拿出證據」不夠：測試通過只代表測到的部分沒壞，不代表做的是對的東西。先列出條件，完成時才有東西可以逐條對照。

### 實作：要求先有會失敗的測試，不指定 skill

要的是結果，不是跑過哪個 skill。2026-11-04 到 12-30 本機 45 個 Claude Code session 裡，`test-driven-development` 只在 1 個用過，所以把要求直接寫進流程。

### 給別人看：另外整理一份，而且只有一份

設計文件寫給 Agent 接著做計畫，PM 和主管不好讀。決定又散在 PM 規格、和 Agent 的對話、會議裡，沒有一處看得到全貌。所以要給別人看時，用 `to-doc` 把這些整理成同一份，之後每次討論都更新它。沒有別人要看就不寫，少一份要同步的文件。

### 上線後：設計文件不再更新

同一個行為寫在越多地方，改一次就要同步越多份，漏掉的那份會誤導 Agent。例如改一條規則，程式、測試、API 文件、功能說明和設計文件都要跟著改；設計文件通常寫完就沒人再動，也很少標明已過時，Agent 分不出哪些還有效。

所以上線後以程式、測試和 API 文件為準，設計文件標「歷史紀錄」，留著查當初為什麼這樣決定。

## 🧰 為什麼這樣管工具

- **每個動作只指定一個 skill**：避免同一件事做兩次，結果也比較一致。
- **不刪用不到的 skill，用政策決定何時用**：不必自己維護一份修改版，換 Agent 或上游更新時也不用重做。
- **政策優先於 skill 的「必須呼叫」**：否則 superpowers 的啟動指示會讓每個任務都回到完整流程。
- **不用 `verification-before-completion`**：政策已要求完成前拿出證據，再跑一次是重複。
- **保留 superpowers 的啟動 hook**：2026-10-14 掃了本機 48 個 session，有 9 個（19%）是 Agent 自己呼叫 superpowers skill，關掉可能讓該自動觸發的變少。樣本小，也分不出是不是 hook 的功勞。

## 🔍 和其他做法的比較

| 做法 | 怎麼處理流程 | 本政策的取捨 |
| --- | --- | --- |
| [task-sizing skill][dev-sizing] | 依行數和檔案數分 S、M、L，拿不準往大的算 | 採用三級，改依風險判定 |
| [superpowers-lite][sp-lite] | 14 個 skill 刪到 4 個，縮短啟動指示 | 同樣想減少流程，但不刪 skill |
| [mattpocock/skills][matt] | 先問清楚，工作會跨 session 才寫規格 | 採用它的 grilling，規格改依等級決定 |
| [pstack][pstack] | 作者主張「the best spec is code」，預設不規劃，靠實際操作產品來驗證 | 採用重視驗證的想法，但保留動手前的核准 |

## ❓ 還沒確定的事

- **gstack 要不要留**：主要只用到 `review`。接下來 2～3 次 L 審查會和 `ponytail-review` 加 `mattpocock-code-review` 一起跑，比較後再決定。
- **啟動 hook 有沒有用**：可以關掉一段時間，再比較 Agent 自己呼叫 skill 的比例。

## 📚 參考來源

- [obra/superpowers issue #1600：System prompt token overhead][sp-1600]
- [obra/superpowers issue #512：brainstorming/writing-plans SKILL efficiency][sp-512]
- [tomaibuilder/superpowers-lite][sp-lite]
- [I Made 5 Custom Skills to Stop Claude Code from Ignoring Its Own Rules（DEV Community）][dev-sizing]
- [Claude Code Superpowers: Structured AI Development Plugin（DataCamp）][datacamp]
- [grill-me vs Superpowers: A Full Comparison of Two Agent-Skill Paths][ryanuo]
- [mattpocock/skills][matt]
- [cursor/plugins：pstack][pstack]

[sp-1600]: https://github.com/obra/superpowers/issues/1600
[sp-512]: https://github.com/obra/superpowers/issues/512
[sp-lite]: https://github.com/tomaibuilder/superpowers-lite
[dev-sizing]: https://dev.to/minatoplanb/i-made-5-custom-skills-to-stop-claude-code-from-ignoring-its-own-rules-4m79
[datacamp]: https://www.datacamp.com/tutorial/claude-code-superpowers
[ryanuo]: https://ryanuo.cc/en/posts/grill-me-vs-superpowers
[matt]: https://github.com/mattpocock/skills
[pstack]: https://github.com/cursor/plugins/tree/main/pstack
