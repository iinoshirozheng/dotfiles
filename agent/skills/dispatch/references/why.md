# Dispatch — 為什麼這樣設計

SKILL.md 只放「怎麼做」；這裡放「為什麼」、來源、以及每條規則背後真的撞過的事件。SKILL.md 裡的 `（why §N）` 指到這裡的節號。**這些段落存在的目的是防止未來的 session 把設計「簡化」掉**：改任何一條規則前先讀對應的節，如果理由已經不成立再改，並把新理由寫回這裡。

## §1 路由軸是風險與含糊度，不是行數

一行但動到 auth 的改動要過 advisor；三百行的機械性 rename 給 worker 就好。這個軸線在 2026-09-03 的外部對照 review 裡被確認為 2026 年業界共識：supervisor/orchestrator 加上回傳壓縮摘要的 in-session subagent 是預設形狀（Anthropic multi-agent research system；Cognition "Multi-Agents: What's Actually Working"，2026-04）。single-writer 紀律（lead 合併一切、peer 只寫自己的 worktree、Gemini 只出草稿）對應 Cognition 的 single-threaded-writes 原則，parallel-writer swarm 仍是具名的反模式。

## §2 生命週期對應表的來歷

SKILL.md 那張「階段 → 角色」表不是新規則，是把同一套風險/含糊度判斷對應到 `using-agent-skills` 的 16 階段，方便照著走時直接查。它是從這個專案實際撞過的任務長出來的（Track A/B/C 的實作分工、advisor 的對抗性 review、Gemini 的草稿分工都是真的跑過的案例），套用到新專案時仍要用風險/含糊度重新檢查，不要死背。

每列的理由：interview-me、idea-refine 是跟使用者對齊意圖的階段，委派掉等於換人在跟使用者對話；spec 是對齊後的產物，但「怎麼分模組」是架構決策；planning 可選 fresh subagent 交叉檢查，是對抗性 review 的輕量版；context-engineering 與 test-driven 是高量、sonnet 等級的工作；source-driven 查文件是高量但正確性要求高，Gemini 只能篩多模態素材，不能取代 subagent 的最終產出；doubt-driven 與 code-review 走 fresh subagent 是 §4 的實證預設，「一次性審查」vs「持續對話」才是分界，不是輕重；security 與資料遷移強制 advisor，因為路由表本來就把 auth、資料遷移列為高風險；incremental-implementation 直接對應路由表最上面兩列，Track A/B/C 的實作就是這樣分的；frontend-ui-engineering 的視覺比對給 Gemini，因為多模態是它在路由表裡唯一的用途，UI 實作邏輯本身仍是 Claude；documentation-and-adrs 的文件草稿正是 Gemini 那一列的典型案例，技術精確度要求高時直接 subagent；git-workflow 與 shipping 就是 CLAUDE.md 定義 lead 角色時說的「整合、review、合併」本身。

四項刻意不寫死（api-and-interface-design、ci-cd-and-automation、observability、performance-optimization）：它們的風險等級高度依賴專案，寫死會在低風險場景逼你多繞一手 advisor，或在高風險場景漏掉審查。判斷原則：內部工具介面給 subagent、對外公開 API 強制 advisor；pipeline 機械調整給 subagent、影響部署行為或權限範圍的比照高風險；加 log/metric 是 subagent 等級、會吵醒人的 alert 閾值值得過 advisor；量測剖析給 subagent、基於量測的架構級改動走 advisor。

## §3 Subagent 定義檔用設定欄位，不用人設散文

三個定義檔（worker、researcher、reviewer）的差別在設定欄位強制了什麼。`disallowedTools` 讓「不派工、不改檔案」變成 harness 執行的限制而不是自律；`maxTurns` 讓派工訊息裡的預算變成真的擋得住的那一道（到頂回傳部分結果，lead 決定要不要續跑）。2026-09-03 advisor review 的 finding 3 要求「預算在花費前強制」，這是它的落地。同日證據：普查 worker 超出預算約五成，只靠自律回報。

反例：claude-flow 由 `ruflo init` 產生的 108 個 agent 檔，1.66 MB，frontmatter 只有 name 和 description，沒有一個設 model 或 disallowedTools，本體是通用人設散文。每個 description 都進 agent 清單、每輪吃 context，路由又只是 Claude Code 自己的 Task tool，程序層零新增。不要為了「看起來完整」加人設檔。

已知缺口：`disallowedTools` 關不掉 Bash，`sed`、`codex exec`、`herdr agent start` 都還能跑，所以「不能改檔案」對 researcher 和 reviewer 只是設定擋住 Edit/Write，Bash 那條路仍靠指令約束，lead 審完要 diff 一次被審的 artifact。三個定義檔都不設 `memory`：worker 和 researcher 是為了不跨任務錨定，reviewer 是 §4 的 context 分離。

並行上限 4：再多，lead 自己就變成 MAST 說的協調失敗面（§12）。停擺規則來自 2026-09-04 的事件：一個 fable reviewer 在 harness 600 秒無進展 watchdog 被砍，沒有任何產出；換 opus 重跑回了 12 個經驗證的問題。同模型重試在這種失敗上沒有依據，換家族有。

定義檔延遲：2026-09-04 剛寫完 reviewer.md 就派，得到 `Agent type 'reviewer' not found`，隔了兩個回合清單才更新並帶著正確的工具限制出現。所以「等一下再派」是對的，「重開 session」是過強的結論。

## §4 對抗性 review 為什麼預設是 fresh subagent，不是 advisor

不是隨意的選擇，是驗證過的結論。Cross-Context Review（arXiv 2603.12123，2026-03，360 次 review）：fresh-session review 比 same-session 在關鍵錯誤偵測高 11 個百分點（40% vs 29%，p<0.01），效果來自「context 分離」本身；同一 session 裡重審一次沒有幫助（p=0.11），所以效果不是來自「審兩次」，必須是全新 context。同一篇論文發現連 spec 一起給反而略降偵測率（23.8 vs 24.6 F1，artifact-only 最高 28.6），所以 defect-hunt 只給 diff，spec 符合度另開一個 pass 才給標準。單一論文、注入錯誤的設定，是可以試的精煉，不是定律。

advisor 不再是預設對象，不是因為它審得不好，是因為 fresh subagent 天生沒有「advisor 是全域唯一單執行緒 session」這個併發瓶頸，審查品質理論上打平，但沒有忙碌檢查和排隊成本。advisor 的暖 context 價值也被它自己的自清協定（§6）交出去了：累積的視角活在 docs/decisions.md，任何 fresh session 都讀得到。真正需要 advisor 的是跨多輪的深度諮詢（同一個決策來回討論好幾輪）或罕見的全專案級 review，價值來自持久的對話脈絡本身。

這條規則套到 skill 自己身上的證據：2026-09-04 第一次對 SKILL.md 的改動開 fresh review，抓到一個寫錯的事實（把當時 settings.json 的全域 model 值寫死，review 時它已經變了）；第二次抓到 10 個一致性錯誤，包括兩條相鄰 bullet 對「要不要給驗收標準」下相反的指令。改流程文件跟改程式碼一樣會出錯。

`codex review` 是這個預設的另一個可選執行者，不是取代：同一個原則（diff-only、不塞 spec）也適用，只是換完全不同供應商的模型來看，同一個 bug 兩邊都沒看到的機率比同供應商兩次 fresh review 更低。

## §5 有損輸出必須附回復路徑

worker 的回報是摘要，lead 只看摘要就下判斷。rtk 的 tee-and-hint 規則是「never show +N more without a recovery path」：摘要可以有損，但沒有回復路徑的有損輸出等於沒有證據。套到人身上一樣成立，所以每個 subagent 回報末尾要寫完整證據在哪（指令、檔案路徑；pane agent 另加 transcript，in-session subagent 拿不到自己的 transcript 路徑，不要要求它）。

## §6 Advisor 為什麼常駐又自清，不要改成「用完就關」或「永遠不清」

advisor 的 /clear 判斷與決策落地規則在 CLAUDE.md 的 advisor role 段落，由它自己執行，實測有效：先判斷這次任務是否需要目前的對話歷史，把尚未記錄的決策寫進 `docs/decisions.md` 之後才清。**這是刻意的設計。** 關閉會失去暖啟動與跨任務累積的架構視角；永遠不清會讓 context 無限增長，還會讓 review 錨定在自己過去的結論上。先落地再清，兩邊的好處都留住。§4 的論文後來獨立佐證了這點：先落地再清等於每次任務都拿到 context 分離的效果。

peer 直連 advisor 的忙碌檢查機制（`herdr agent get advisor` 看 `agent_status` 不是 `working` 才發）保留，但實務上只在真正的深度諮詢或全專案級 review 用到，頻率比原設計預期低很多；不要誤以為它是 peer 平常的溝通管道。peer 不能自己建 advisor pane，因為那違反「不建立 pane/tab/workspace」的角色限制。

派工給 peer 時告知 advisor 的存在與用途，並分清兩種問題：架構層級的含糊可以直接問 advisor，使用者才能拍板的產品決策（例如按鍵綁定衝突）要回報 lead。兩種問題性質不同、路由對象不同，不要混在一起教。

pane 重用規則的事件：2026-09-04 發現 `w2:pA` 掛著 advisor 標籤但只是一個 shell（`agent_status: unknown`），原本的流程會再 split 一個，每次重啟多一個孤兒 pane，很快吃掉每 tab 6 pane 的上限。

## §7 模型過載與額度用完是兩種失敗，處理方式不同

過載是暫時的伺服器容量問題，同供應商換低一階模型通常就能繼續。`herdr agent_status` 對「卡在 API 重試迴圈」仍顯示 `working`，不會變 `blocked`，所以 `agent wait --until blocked` 偵測不到，必須主動 `agent read --source visible` 看 `529 Overloaded` / `Retrying`。529 事件當時是靠人工讀 pane 才發現的，這是規則的來源。先查 status.claude.com 確認是已知事故再降級，否則降級沒有意義；切換前 in-flight 的請求會在原模型跑完重試，不會自動轉移，所以換完要重新 prompt。降級鏈只針對 advisor 固定的 fable；peer 沒有另外指定，遇到就請使用者決定，不要自作主張改 peer 的模型。

額度用完是帳號/方案的用量上限，同供應商底下換哪個模型都一樣打不通，因為額度是整個帳號共用的。唯一的解法是等重置，或改派到完全不同的供應商（不同的訂閱、不同的用量池）。偵測文字兩個都是真的撞過的：Claude `Claude usage limit reached. Your limit will reset at [time]`；Codex `You've hit your usage limit... try again at [time]`（印在 stderr）。Gemini/agy 還沒撞過，第一次遇到把實際文字補進 SKILL.md，不要憑空猜。這個 fallback 只對可以被重新指派的工作有效；lead 自己的額度用完沒有 fallback，因為 lead 本身就是 Claude，沒有另一層協調者能幫它換供應商，只能等重置或由使用者手動換整個 session 的模型。這是結構性限制，誠實面對比假裝有解法重要。

## §8 Peer：模型要明寫、milestone 要小、回報後要凍結

模型明寫的事件：2026-09-04 同一天內 `~/.claude/settings.json` 的全域 `model` 從 `claude-fable-5-1[1m]` 變成 `opusplan`（同一台機器、間隔不到一小時，fresh review 抓到的）。任何 session 用 `/model` 都會改寫它，所以「不帶 --model 就是 opusplan」不成立，「不帶就跟 lead 同級」也不成立，只有明寫才知道 peer 在跑什麼。advisor 的 `-- --model fable` 要明寫是同一個理由。

peer 用強模型不省錢：Cognition 的 Smart Friend 實驗失敗在主體不對稱地弱的時候（「the gap was too wide in exactly the places that mattered: knowing when to escalate」），2026-09-03 review 因此 ratified 不把 peer 降成便宜模型。

milestone 切成可獨立合併的小塊，讓 lead 增量合併：長期不合併的分支在 main 後面爛掉，是 worktree 模式最常見的失敗。但不是鐵律，一個本來就不長、切了反而破壞完整性的 workstream（Track C 那種前後階段緊密依賴的實作）一次做完再合併也合理；判斷基準是「分支活多久、跟 main 差多少」，不是任務類型。

回報 milestone 後凍結（不改工作區檔案、不 commit，直到 lead 回覆）：lead 在 review 的分支不能還在動，否則 lead 在 worktree 裡跑的測試對應的是沒回報過的程式碼。這跟 Symphony 把 `Human Review` 做成硬狀態（進去後 agent 不得再碰碼）是同一個理由。

## §9 Gemini 為什麼只出草稿

2026 年多篇模型比較文章的一致結論：Gemini 便宜 4–7 倍、快 3 倍，多模態（截圖、圖表、影片素材）和長鏈工具呼叫是它獨有的強項；但幻覺率明顯偏高，多檔案重構的一致性不如 Claude，長鏈編輯的正確性追蹤也較弱。所以路由原則是「Gemini 出草稿或做分析，Claude 校對定稿」，不是拿它取代 advisor/peer 做需要跨步驟保正確性的工作，那正是路由表要保護的高風險區，不因為便宜而讓步。Cascade routing 的通則：監看升級/重做率，一個大多流量都被重寫的分層比不分層還貴，這是派工日誌（§11）要算的第一個數字。

2026-09-05 修訂：原本把觸發寫成「高量、低風險、可平行」，那是三個要當場拿捏的形容詞，實測結果是一次都沒觸發（見 §14）。改成機械判準：**輸入裡有截圖、圖片、影片或要做 UI 視覺比對就先過 Gemini**。這一條跟成本無關——subagent 根本讀不到圖，這是能力邊界，不是省錢偏好。「只出草稿、Claude 校對定稿」的限制不變。

## §10 Codex 為什麼派給它

2026 年 Terminal-Bench 2.0 資料：Codex 在 terminal/shell 密集任務（編譯、架伺服器、系統管理、資料流程）上實測 77.3% vs Claude 65.4%，每個任務平均少耗 3–4 倍 token，200K context。跟 Gemini 的定位不同：Gemini 是便宜的草稿產出，Codex 是特定任務類型上真的比較強，而且原生就有 `codex review` 這個 diff-only 指令，等於一個不用自己組 prompt、而且是另一個供應商的 fresh subagent（§4）。

版本陷阱是真的撞過的：Homebrew 的 codex 落後時會炸 `unknown variant 'max', expected one of 'none','minimal','low','medium','high','xhigh'`，或 `The 'gpt-5.6-sol' model requires a newer version of Codex`。看到就 `codex update`，不要以為是帳號或網路問題。Codex 的整合沒有 hook（rtk 對 Codex 也只有 AGENTS.md 提示），所以跨供應商派工到 Codex 不能假設它會自動用任何 Claude 側的 hook。

2026-09-05 修訂：上面那段數字支持的是「terminal/shell 密集任務**預設**派 Codex」，但原本的路由表把它寫成「加強/交叉比對選項，不取代 fresh subagent 預設」，等於用自己的證據論證了一個備案。措辭的代價是實測 0 次真實派工（§14）。現在 terminal 密集改為預設路由，`codex review` 與 fresh subagent 改為兩者都跑——跨供應商的第二雙眼睛邊際成本接近零，而漏掉的正確性缺陷不是。

## §11 派工日誌為什麼要有、為什麼要用 hook

沒有紀錄的話，「Gemini 這一層值不值得」「advisor 的審查命中率高不高」「subagent 的重做率多少」永遠答不出來。2026-09-03 的 advisor review 把「沒有 ledger」列為 P0（Anthropic 的第一條生產教訓是 build observability first）。但寫成「一行 echo 的習慣」之後六天內一筆都沒記：靠記憶的紀錄等於沒有紀錄。所以派出那一半改成 hook（`~/.claude/hooks/dispatch_ledger.py`，PostToolUse 加 SubagentStop，async，只在 `HERDR_ENV=1` 時寫，只認指令位置上的派工指令，複合指令逐段判斷）；結果那一半（採用了沒、是不是整段重寫）仍手動，因為那是 lead 的判斷。hook 的 settings.json 接線 lead session 自己做會被 auto mode 的 classifier 擋下，只能由使用者做。有了兩半，Gemini/Codex 草稿採用率、advisor 諮詢改變結果的比例、subagent 重做率都能用 `jq` 算，數字說了算。可選的第二步：Claude Code 原生 OTel 匯出做 token/成本儀表板。

## §12 明確排除的理由

MAST（"Why Do Multi-Agent LLM Systems Fail?"，NeurIPS 2025）：inter-agent misalignment／協調失敗佔全部失效案例的 36.94%，是三大類裡最大的一類。所以不要為了「看起來更完整」加這些：latency SLA（沒有即時性要求）；agent mesh／群體通訊（現在是 lead 為中心的星狀拓撲、單一合併點，改成網狀直接踩進協調失敗類別）；遞迴 peer 階層（CLAUDE.md 明文禁止，階層越深失敗面越大）；路由閘道（路由表由 lead 人工判斷即可覆蓋所有已知情境）。2026-09-04 的工具普查（Paperclip、Gas Town、Vibe Kanban、Superset、Symphony、claude-flow 等 14 個）確認了同一件事：它們幾乎都停在「把多個 agent 跑起來」那一層，換過去等於多一個控制平面，流程層的東西還是得重寫。延後的觸發條件：peer 超過四五個再考慮 Symphony 式的任務狀態檔和 Gas Town 式的合併佇列；有非工程的人要看進度再疊看板。

## §13 分割與等分

先直切成 3 欄再往下疊，3 欄 × 2 列正好是每 tab 6 pane 的上限。單次 split 切不出等分的三欄（會變 1/2、1/4、1/4），所以每次分割後的 resize 校正不可省略。往下疊時挑列數最少的欄，同列數挑最左邊，是為了版面可預測。

## §14 為什麼規則要離開 skill body，搬一份到 SessionStart

2026-09-05 實測，skill 上線後 tenzoo + Doomojo 共 54 個 session：**只有 2 個（3.7%）真的用 Skill 工具載入過 body**，而且兩次都是模型自主判斷，不是使用者打 `/dispatch`。其餘 96% 的派工決策，是只看著 frontmatter 那一行 description 做的。同期 ledger：`codex` 真實派工 0 次（唯一一筆是 `codex review --help` 的 hook 測試）、Gemini 0 次，而兩個 CLI 都裝好也登入了（codex 0.153.0 + `~/.codex/auth.json`；agy 1.1.26，`agy models` 抓得回清單）。所以那不是判斷失敗，是**根本沒進入判斷**。

推論很直接：一份載入率 3.7% 的檔案，改它的內文只影響 3.7% 的決策。所以做了三件事，而不是繼續加規則：

1. **description 重寫**——它是 96% 的 session 唯一看得到的東西，措辭從「可派給」改成各自的預設場景。這是全套改動裡槓桿最高的一行。
2. **SessionStart 路由卡**（`~/.claude/hooks/dispatch_routing_card.py`）——把「每個 session 都必須成立」的預設路由與額度 fallback 印進 lead session 的開頭，約 20 行、幾百 token。**它要接上 `settings.json` 才生效**，而那一步 lead session 自己做會被 classifier 擋；沒接的期間，本檔和 SKILL.md 的規則一樣只有 3.7% 的 session 讀得到，別把「已經寫下來」當成「已經生效」。這跟 §11 的結論是同一條：靠記憶（或靠模型自己想起要載入）的規則等於沒有規則，能自動的就別靠自律。卡片刻意只放摘要，需要超過一行講清楚的仍留在 SKILL.md，否則兩份會各自長大然後互相矛盾。
3. **ledger 記反事實**（`prompt_head`、`alt_route`）——原本的日誌只記得贏家，「這筆是不是圖方便才給了 subagent」問不出來。加了關鍵字提示後，誤派候選是一句 `jq`。它是候選清單不是判決，偽陽性必然有；重點是讓下一次的路由修訂有數字可依，而不是再靠印象。

還有一層是摩擦，不是規則：subagent 是一次 tool call、結果自動回到 context，而路由表原本要求 Gemini 走 split pane → rename → 輪詢 → 人工搬回結果。同樣的產出摩擦差好幾倍，模型每次都會選便宜那條，路由卡能對抗這個偏好但消不掉它。

**這一條在寫下的當天就被自己推翻了**：本來記的是「`agy` 沒有等價的非互動模式，等它有了再改」，接著跑 `agy --help` 才發現 `-p/--print` 一直都在。憑印象寫下的限制，讓一整條路由多繞了 pane。所以 Gemini 的預設改成 headless 一行指令，跟 `codex exec` 同一個形狀，pane 只留給真的要多輪對話的情況——摩擦是可以消的，只是沒人去查。這也是 §14 自己的教訓：不要把「我以為工具不支援」寫成架構理由。

同一次實測還撞出兩個安靜的失敗模式，都寫進 SKILL.md 了：`codex exec` 額度用完時錯誤只在輸出裡、**exit code 是 0**；`agy -p` 需要工具權限時 headless 無法提示，直接 auto-deny 並印一行 `no output produced`，**exit code 也是 0**。跨供應商派工不能靠 exit code 判斷成敗，尤其背景跑的時候——它會安靜地回傳一個空結果，看起來就像做完了。agy 的唯讀分析因此改成把檔案內容內嵌進 prompt：不需要工具，就不會撞權限。

### §14 附記：兩跑 review 第一次實跑的結果（2026-09-05）

新規則「fresh subagent ＋ 跨供應商交叉比對，兩者都跑」在它自己身上跑了第一次。`codex review` 那一跑撞到額度上限（見上），照 fallback 改派 `agy -p`。產出：

- **Gemini（`gemini-3.1-pro-high`）2 條，全部成立**：`SEGMENT_SPLIT` 不理引號，`echo "a && codex exec x"` 會被切成兩段而把後半記成真派工；`CMD` 的 env 前綴 `=\S*` 吃不下 `FOO="a b" codex …` 而漏記。它同時正確判斷 SessionStart 的接線語意沒問題。
- **fresh subagent（opus，diff-only）10 條，全部成立**：包含上面第一條的獨立發現，外加 `subagent_stop` 在真實 ledger 上是 27:6:1（stop:派工:對得上）的雜訊、文件用現在式宣稱路由卡已生效但 `settings.json` 還沒接、整份 settings 快照用 `cp` 套用會回捲期間的 `/model` 改動、誤派率那行 `jq` 會除以零、`--help` 過濾器會連真派工一起丟掉、`reviewer` 行是 `alt_route` 的必然偽陽性、測試不隔離 `HERDR_ROLE`、五個負向斷言在 hook 整支死掉時照樣綠。

兩件事值得記下來。第一，**交叉比對不是形式**：兩邊獨立抓到同一條分段缺陷，而那條缺陷當時已經污染了正式 ledger——`why.md` §14 拿來當證據的 codex 計數裡，有兩筆是假的。第二，**便宜那跑不是次級品**：Gemini 只花了一次 headless 呼叫就抓到兩條真缺陷，其中一條是最嚴重的那條。它的產出仍然經過 Claude 校對才採用（§9 的原則沒有鬆動），但「Gemini 只配做草稿」這個印象，在這個樣本上不成立。

`alt_route` 的第一版在真實資料上算出 0.909 的誤派率——11 筆裡 10 筆命中，數字等於沒用。校準了三件事後降到 1/11，而那 1 筆是真的該給 Codex 的系統管理任務：英文關鍵字全部 `\b` 錨定（`deploy_aws.py` 不再算部署任務）、只掃 description 加 prompt 第一行（背景說明裡什麼詞都有）、補上 `ssh|crontab|systemctl` 這類真正的系統管理訊號。**一個指標第一次算出來的數字要拿真實資料校準過才能用**，否則它只是在量測關鍵字表本身。

## 來源

cognition.com/blog/multi-agents-working（2026-04）；cognition.com/blog/dont-build-multi-agents（2025-06）；arXiv 2503.13657（MAST，NeurIPS 2025）；arXiv 2603.12123（Cross-Context Review）；anthropic.com/engineering（multi-agent research system）；opentelemetry.io/blog/2025/ai-agent-observability；code.claude.com/docs/en/hooks、/sub-agents；Doomojo `docs/decisions.md` 2026-09-03 與 2026-09-04 各條；rtk `docs/guide/resources/savings-explained.md` 與 `src/core/tee.rs`；openai/symphony `SPEC.md`。
