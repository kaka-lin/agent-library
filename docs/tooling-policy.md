# 工具使用政策的設計依據

> [!NOTE]
> 本文件最後更新日期：2026-10-14。說明 [rules/tooling-policy.md](../rules/tooling-policy.md) 為什麼這樣設計，以及和社群做法的比較。規則本身以該檔為準，本文件不會被部署給 Agent。

## 📌 要解決的問題

superpowers 把每個任務都帶進同一條完整流程：brainstorming、寫計畫、TDD、審查。複雜功能用得上，但改一行字也要跑一輪，token 和時間都浪費在流程上。社群的回報集中在三類：

- **固定開銷**：每個 session 開頭就注入的內容。[issue #1600][sp-1600] 量到 superpowers 在 system prompt 加了約 3,315 tokens，其中 `using-superpowers` 的啟動指示約 1,240 tokens；回報者估計精簡版只需約 600。[issue #190][sp-190] 回報所有 skill 預先載入佔了約 22k tokens。維護者在 v6.1.0 精簡了每個 session 注入的啟動內容。
- **規劃成本**：[issue #512][sp-512] 指出大型計畫檔會被反覆重讀，耗掉數萬 tokens；[#762][sp-762]、[#1648][sp-1648] 回報更新後或規劃時 token 暴增，後者以「not planned」關閉。
- **小任務被拖長**：DataCamp 的教學指出它在簡單任務上[顯得笨重][datacamp]，修個小 bug 不需要四階段除錯流程。

## 🔍 社群怎麼處理

### 依任務大小分級

DEV Community 有人寫了一個 [task-sizing skill][dev-sizing]，和本 repo 的做法最接近：

| 等級 | 判定 | 要做的事 |
| --- | --- | --- |
| S | 少於 20 行、單一檔案 | 直接做，不規劃 |
| M | 20～100 行、2～5 個檔案 | 寫三行計畫，取得確認後執行 |
| L | 100 行以上或 5 個檔案以上 | 先研究，寫計畫文件，審查後才實作 |

它的取捨規則是「拿不準時往大的算」。

### 砍掉用不到的 skill

[superpowers-lite][sp-lite] 是 superpowers v6.3.0 的非官方精簡版，作者依五個月、4,708 個 session 的實際使用紀錄刪減：

- 14 個 skill 只留 4 個（設計、規格、除錯、分派），總字數從約 20,700 字降到約 2,300 字。
- 6 個 skill 一次都沒觸發，包括 `test-driven-development`、`verification-before-completion` 和兩個審查 skill。
- SessionStart hook 注入的 485 字強制指示出現在 3,648 個 session，只在 57 次派上用場，命中率 1.6%；改成 60 字的指引。
- 產出計畫的 session 中，規劃佔了 38% 的花費。

作者的結論是「保留設計紀律，刪掉強制層」。

## ⚖️ 本 repo 的 S/M/L 和社群做法的差異

整體方向一致：小任務不跑流程，大任務才走完整的設計、計畫、審查。差異在三處，都是刻意的選擇：

- **依影響範圍分級，不依行數或檔案數。** 改名動到十個檔案仍是機械式修改；只改一個檔案的認證邏輯卻可能出大事。行數好算，但量不到風險。
- **拿不準時一律選 M，task-sizing 則一律往大的算。** 兩段的升級成本不同：S 升到 M 只多一段設計和一次審查，卻能擋下「沒問就改」的錯，所以往大算；M 升到 L 要多跑設計文件、執行計畫和 TDD，成本高，中途發現變大再升級即可，所以不往大算。碰到認證、機敏資料、刪除資料或 schema 時例外，一律選 L。
- **不刪 skill，用政策決定何時用。** superpowers-lite 是直接刪；本 repo 保留完整安裝，由政策的「每個動作用哪個 skill」對照表指定唯一的 skill，並宣告政策優先於 skill 和 hook 的「必須呼叫」。好處是換 Agent 或 skill 更新時不用重新維護一份 fork。

## 🗣️ grilling 與 superpowers brainstorming

兩者都在開工前把需求問清楚，但定位不同：

| 比較 | `mattpocock-grilling`／`mattpocock-grill-me` | superpowers `brainstorming` |
| --- | --- | --- |
| 觸發 | `mattpocock-grill-me` 只能手動（`/mattpocock-grill-me`）；`mattpocock-grilling` 可由 Agent 依政策主動呼叫 | 由 `using-superpowers` 的啟動指示要求每次創作前都跑 |
| 做法 | 把決定畫成決策樹，一輪問完目前能問的題目，每題附建議答案 | 釐清目標、對象與成功條件，產出設計文件 |
| 產出 | 只有雙方的共識，不寫檔案 | 設計文件，接著交給 `writing-plans` |
| 硬性關卡 | 無；問到沒有疑問、使用者確認才動手 | 設計文件經使用者核准前不准寫程式 |
| 成本 | 輕 | 中到高 |

比較文章普遍認為兩者互補：[ryanuo.cc][ryanuo] 形容 grill-me 是「壓力測試的基本工具」，superpowers 是「預設的工程作業系統」，並提到先 grill 再交給 superpowers 的混用法。也有使用者回報 grill-me 的問答[比 brainstorming 省 token][glean]，但都是個人經驗，沒有對照實驗。

本政策的分工：

- **S、M 有未決定的事**：用 `mattpocock-grilling`。
- **L 或只有模糊想法**：用 `brainstorming`，因為後面的 `writing-plans` 需要它產出的設計文件。
- **不混用**：同一件事不先 `mattpocock-grilling` 再 `brainstorming`。比較文章建議的混用法會把同一批問題問兩次，正是本政策要避免的開銷。

## 💡 依研究做的調整

- **拿掉 `verification-before-completion`（已採納）。** 政策的「不分等級的規則」已要求完成前拿出驗證證據，superpowers-lite 也把這條從 skill 移到 CLAUDE.md。它已從對照表移除，改列在「不主動用」清單，避免同一件事做兩次。
- **保留 superpowers 的 SessionStart hook（未採納關閉）。** 關掉的前提是本機也像 superpowers-lite 那樣幾乎用不到。2026-10-14 掃了本機 48 個主對話 session，結果不成立：

  | 項目 | 數字 |
  | --- | --- |
  | 被 hook 注入 `using-superpowers` 的 session | 48（全部） |
  | 有呼叫 superpowers skill 的 | 13（27%） |
  | 其中使用者沒提到相關字眼、由 Agent 自己呼叫的 | 9（19%） |
  | hook 每次注入的內容 | 約 3,192 bytes |

  19% 遠高於 superpowers-lite 的 1.6%，關掉可能讓 `systematic-debugging`、`brainstorming` 這類該自動觸發的 skill 變少。限制：樣本小，也分不出這 9 次是 hook 促成的，還是光靠 skill 描述就會觸發。之後要再評估，可以關掉 hook 一段時間再比較同一個比例。

## 📚 參考來源

- [obra/superpowers issue #1600：System prompt token overhead][sp-1600]
- [obra/superpowers issue #190：All Skills Preloaded at Startup Consuming 22k+ Tokens][sp-190]
- [obra/superpowers issue #512：brainstorming/writing-plans SKILL efficiency][sp-512]
- [obra/superpowers issue #762：cost too many tokens][sp-762]
- [obra/superpowers issue #1648：Consumes too much tokens while planning][sp-1648]
- [obra/superpowers RELEASE-NOTES][sp-release]
- [tomaibuilder/superpowers-lite][sp-lite]
- [I Made 5 Custom Skills to Stop Claude Code from Ignoring Its Own Rules（DEV Community）][dev-sizing]
- [Claude Code Superpowers: Structured AI Development Plugin（DataCamp）][datacamp]
- [grill-me vs Superpowers: A Full Comparison of Two Agent-Skill Paths][ryanuo]
- [Switching from Superpowers to mattpocock/skills: Less Token Waste, More Control][glean]
- [Comparing superpowers vs. mattpocock/skills（Zenn）][zenn]

[sp-1600]: https://github.com/obra/superpowers/issues/1600
[sp-190]: https://github.com/obra/superpowers/issues/190
[sp-512]: https://github.com/obra/superpowers/issues/512
[sp-762]: https://github.com/obra/superpowers/issues/762
[sp-1648]: https://github.com/obra/superpowers/issues/1648
[sp-release]: https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md
[sp-lite]: https://github.com/tomaibuilder/superpowers-lite
[dev-sizing]: https://dev.to/minatoplanb/i-made-5-custom-skills-to-stop-claude-code-from-ignoring-its-own-rules-4m79
[datacamp]: https://www.datacamp.com/tutorial/claude-code-superpowers
[ryanuo]: https://ryanuo.cc/en/posts/grill-me-vs-superpowers
[glean]: https://glean.smartcoder.ai/en/a/switching-from-superpowers-to-mattpocock-skills-less-token-w-y7bggx
[zenn]: https://zenn.dev/kanagen/articles/claude-code-skills-superpowers-vs-mattpocock?locale=en
