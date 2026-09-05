---
name: dispatch
description: Herdr 團隊派工流程 — 封閉的實作與查證用 in-session subagent；terminal/shell 密集（部署、編譯、系統管理、CLI）預設派 Codex（`codex exec`，headless）；輸入含截圖／圖片／UI 視覺比對預設先過 Gemini（`agy`）出草稿再由 Codex 校對；對抗性 review 用 fresh subagent ＋ `codex review` 兩跑；跨模組與高風險找 advisor（fable 常駐 pane），獨立多小時工作流開 peer（opusplan ＋ worktree）；某一家額度用完就跨 Codex/Codex/Gemini 改派而不是重試。當使用者要求派工、分派任務、協調多個 coding agents，或 lead 判斷任務適合委派時使用。需要 HERDR_ENV=1，且僅限 lead 主 session 使用。
---

# Dispatch — Herdr 團隊派工

這份檔只寫「怎麼做」。每條規則的理由、來源、撞過的事件在 `references/why.md`，以 `（why §N）` 指到節號。**改任何規則前先讀對應的節；理由不成立才改，並把新理由寫回去。**

## 前置檢查

```bash
test "${HERDR_ENV:-}" = 1
```

檢查失敗，或本 session 不是 lead 主 session（`HERDR_ROLE` 為 advisor/peer，或自己是 subagent），就不派工，直接自己完成。

## 路由表

判斷基準是**風險與含糊度**，不是行數（why §1）。

| 任務特徵 | 執行方式 | 版面 |
|---|---|---|
| sonnet/opus 等級的封閉任務：實作、修 bug、寫測試、重構、查程式碼、跑指令、研究、對抗性 review（diff-only） | in-session subagent（`worker` 實作、`researcher` 查證，sonnet；`reviewer` 審查，opus） | **無** |
| 跨模組變更、需求含糊、架構決策、高風險（auth、資料遷移、公開 API）、需要多輪對話的深度諮詢、少見的全專案級 review | advisor（fable） | lead 所在 tab 的常駐 pane |
| 獨立的多小時工作流：要平行推進、要能隨時看進度和介入 | peer（opusplan） | 專屬 worktree workspace |
| **輸入含截圖／圖片／影片／UI 視覺比對＝預設先過 Gemini**（只有它看得到圖）；高量、低風險、可平行的初稿/草稿 | Gemini（`agy -p`，headless），草稿交回 Codex 校對定稿，不單獨當最終產出 | 無；要多輪對話才開 pane，要改檔且平行才開 worktree |
| **Terminal/shell 密集的自動化（編譯、部署腳本、系統管理、CLI 操作）＝預設走 Codex**，不是 subagent（why §10 的實測差距）；對抗性 review 與 fresh subagent **兩跑** | **Codex**（`codex exec` / `codex review`），headless，不需要 pane | 無 |
| 長駐輔助程序：dev server、測試監看、log tail | `pane run` 一般 pane | 對應**分類 tab** |

## 套用到 agent-skills 生命週期

同一套風險/含糊度判斷對應到 16 階段，套到新專案時仍要重新檢查，不要死背（why §2）。

| 階段 | 角色 |
|---|---|
| interview-me、idea-refine | Lead 親自做，不委派 |
| spec-driven-development | Lead 起草；架構含糊處問 advisor |
| planning-and-task-breakdown | Lead 起草，可選 fresh subagent 交叉檢查 |
| context-engineering、test-driven-development | Subagent（sonnet） |
| source-driven-development | Subagent 查證並產出；多模態素材可先給 Gemini 篩一輪 |
| incremental-implementation | Peer（獨立多小時 workstream）或 Subagent（單一薄片） |
| doubt-driven-development、code-review-and-quality | Fresh subagent（diff-only）**＋ `codex review --uncommitted`，兩者都跑**；高風險才強制 advisor |
| security-and-hardening；deprecation-and-migration 涉及資料遷移 | 強制 Advisor，subagent 不得單獨拍板 |
| frontend-ui-engineering 的視覺比對/截圖驗證 | Gemini 出分析草稿，Codex 校對 |
| documentation-and-adrs | Gemini 出初稿，或技術精確度高時直接 Subagent |
| git-workflow-and-versioning、shipping-and-launch | Lead 親自做，不委派 |

四項由 lead 當場依風險判斷，不寫死（why §2）：`api-and-interface-design` 內部介面給 subagent、對外公開 API 強制 advisor；`ci-cd-and-automation` 機械調整給 subagent、影響部署行為或權限範圍的比照高風險；`observability-and-instrumentation` 加 log/metric 給 subagent、會吵醒人的 alert 閾值過 advisor；`performance-optimization` 量測給 subagent、基於量測的架構級改動走 advisor。

## 任務分類（tab 與 branch 共用）

`FIX`（bug 修復）、`FEAT`（新功能）、`UIUX`（介面）、`UTILS`（工具與雜項）。不好歸類就用最接近的，不要發明新分類；使用者可自行擴充本表。

- **tab label**：大寫分類（`FIX`）。**branch**：`agent/<分類小寫>/<任務>`。**worktree workspace label**：`<分類>/<任務>`。
- 分類 tab lazy 建立、按 label 重用：`herdr tab list --workspace "$HERDR_WORKSPACE_ID"` 找同名 label，沒有才 `herdr tab create --label FIX --cwd "$PWD" --no-focus`。
- lead 和 advisor 留在原 tab，不搬。

## Subagent（in-session，不佔 Herdr 版面）

三個定義檔在 `~/.Codex/agents/`，差別在設定欄位強制了什麼，不在人設散文；三個都不設 `memory`（why §3）：

| 定義 | 模型 | 設定強制 | 用途 |
|---|---|---|---|
| `worker` | sonnet | 不能開 Agent；maxTurns 80 | 實作、修 bug、寫測試、跑指令 |
| `researcher` | sonnet | 不能 Edit/Write/Agent；maxTurns 40 | 讀原始碼、查文件、普查、量測 |
| `reviewer` | opus（派工時可改 fable） | 不能 Edit/Write/Agent；maxTurns 30 | fresh-context 對抗性 review |

- `maxTurns` 是預算的硬上限：到頂回傳部分結果，lead 決定要不要 SendMessage 續跑。派工訊息裡的預算是給它判斷用的。
- `disallowedTools` 關不掉 Bash：researcher 和 reviewer 仍可能經由 Bash 改檔，審完要 diff 一次被審的 artifact（why §3）。
- **新增或改名定義檔不會立刻派得出去**：剛建完就派會得到 `Agent type 'X' not found`，隔一兩個回合清單才更新。等一下再派；等不及就用 `general-purpose` 加 `model` 覆寫，並註明 `disallowedTools` 和 `maxTurns` 不生效。
- **不要再加人設檔**（why §3）。
- **平行派發**：多個獨立任務在同一則訊息裡一次派出，**同時最多 4 個**（why §3）。
- **停擺**：harness 對 subagent 有 600 秒無進展的 watchdog，被砍不會有產出。停擺一次就換模型家族重跑，不要同模型重試；ledger 記 `rework: true`。
- **平行寫同一個 repo** → 加 `isolation: worktree`（Agent tool 自動建立與清理，不進 Herdr 版面）；唯讀任務不用。
- **大量輸出的操作**（跑整個測試套件、大範圍 grep、讀 log）一律丟給 subagent，只收摘要。
- **對抗性 review 預設用 fresh subagent ＋ `codex review`，不是 advisor**（why §4、§10）：重要改動完成後，用 `reviewer` 派一個全新、沒有共享 context 的 subagent，**只給 diff/產出物本身，不給 spec 或驗收標準**，並**同時跑一次 `codex review --uncommitted`**——跨供應商的第二雙眼睛幾乎零邊際成本，只有在改動本身無足輕重時才省略；spec 符合度要查就另開一個 pass。只追影響正確性的 gap，不追風格。**這條規則也適用於這份 skill、`references/why.md` 和 `~/.Codex/agents/` 的定義檔本身**：每次改完就開一次；剛新增定義檔那一輪先用 `general-purpose` 加 `model` 覆寫審。對抗性 review 不預設走 advisor；只有跨多輪的深度諮詢、全專案級 review，或路由表列的高風險項才找 advisor。
- 任務訊息必含：目標、範圍、驗收標準（對抗性 review 例外，見上）、回報格式、**大致的 effort/時間預算**、以及**回報末尾要寫完整證據在哪**（指令、檔案路徑；pane agent 另加 transcript）（why §5）。若明顯超出預算還沒有進展，停下回報而不是自行加碼。

## Advisor（fable、常駐 pane、全域唯一）

1. `herdr agent list` 查 `advisor` 是否存活。
2. **不存在 → 先找舊 pane，再考慮分割**（why §6）。`herdr pane list --workspace "$HERDR_WORKSPACE_ID"` 裡 `label == "advisor"` 且沒有 `agent` 欄位的 pane，原地重啟，不要再 split 一個：

   ```bash
   # 有舊 pane → 原地重啟；pane 的 env 不會保留，角色要重設
   herdr pane run <舊pane_id> "export HERDR_ROLE=advisor"
   herdr agent start advisor --kind Codex --pane <舊pane_id> -- --model fable

   # 真的沒有 → 唯一一次分割（在 lead 所在 tab，方向依「分割與等分策略」）
   herdr pane split --current --direction right --cwd "$PWD" --no-focus --env HERDR_ROLE=advisor
   herdr agent start advisor --kind Codex --pane <回傳的pane_id> -- --model fable
   herdr pane rename <pane_id> advisor
   ```

3. **存在 → 直接 SendMessage 到同一個 advisor session**（ListAgents 對照地址）。永不關閉、永不重建、不開第二個。
4. advisor 收到任務先判斷是否需要目前的對話歷史；不需要時先把尚未記錄的決策寫進 `docs/decisions.md`，再自行 `/clear`（規則在 AGENTS.md 的 advisor role 段落，由它自己執行）。**不要改成「用完就關閉」或「永遠不清」**（why §6）。
5. peer 可以直接找 advisor 做深度諮詢，但發送前必須先 `herdr agent get advisor` 確認 `agent_status` 不是 `working`；忙碌中改成 SendMessage 給 lead 請 lead 轉達。`herdr agent list` 查不到 advisor 時，peer 不得自己建，請 lead 建（why §6）。
6. lead 派工給 peer 時，在簡報裡告知 advisor 的存在與用途：架構層級的疑問直接問 advisor，使用者才能拍板的產品決策回報 lead。

**模型過載時的降級**（why §7）。`agent wait --until blocked` 偵測不到卡在 API 重試迴圈；長時間沒變化就 `herdr agent read <name> --source visible` 看有沒有 `529 Overloaded` / `Retrying`。確認卡住後：
1. 先查 https://status.Codex.com 確認是已知事故。
2. 是 → 原地降級：`herdr pane send-text <pane_id> "/model Codex-fable-5"` 接 `herdr pane send-keys <pane_id> enter`，「Switch model?」確認框再送一次 enter。
3. 還是不行 → `/model opus`（或當下可用的 `/model Codex-opus-5`）。
4. 換完等 pane 回到 `idle` 再重新送出原本的任務；in-flight 的請求不會自動轉移。
5. 這條降級鏈只針對 advisor 的 fable；peer 過載時比照 1–2 確認事故後，請使用者決定，不自作主張改 peer 的模型。

**額度用完（不是過載）時的跨供應商 fallback**（why §7）。這條同時放在 SessionStart 路由卡上，**前提是那支 hook 已經接線**（見「派工日誌」段的檢查指令）——沒接的話它只存在於本檔，也就只有載入本 skill 的 session 知道。

先分辨是哪一種，兩者的處理相反——過載要**等或降級**，額度用完要**換供應商**：

| 供應商 | 額度用完的文字 | 改派到 |
|---|---|---|
| Codex | `Codex usage limit reached. Your limit will reset at [time]` | `codex exec` / `codex review`，或 `agy` |
| Codex | `You've hit your usage limit... try again at [time]`（stderr） | Codex subagent，或 `agy` |
| Gemini（`agy`） | **未驗證**——第一次遇到把原文補進這一列，別留著空格 | Codex subagent，或 `codex exec` |

**額度用完不會讓指令失敗**：2026-09-05 實測 `codex exec` 撞到額度上限時，錯誤印在輸出裡但 **exit code 是 0**；同日 `agy -p` 撞到權限 auto-deny 也是 exit 0。所以偵測一律比對輸出文字，**不能靠 exit code 或 `set -e`**——背景跑的派工尤其會安靜地回傳一個空結果。

處理：
1. 讀到的是 `529 Overloaded` / `Retrying` → 走上面的降級鏈，不是這一段。
2. 確認是額度用完 → 該筆工作**直接改派**，不在同一個供應商裡兜圈子、不重試、不等待。
3. 改派前確認目標供應商真的可用（`codex --version` 要有 `~/.codex/auth.json`；`agy models` 要能抓回清單，抓不回就是沒登入），不要把一個死路換成另一個。
4. 改派後在 ledger 補一行 `outcome`，`task` 註明原供應商額度用完——這是唯一能看出「哪一家先撞牆、撞多頻繁」的紀錄。
5. 只對**可以被重新指派的工作**有效；lead 自己的額度用完沒有 fallback，只能等重置或由使用者手動換整個 session 的模型。

## Peer（opusplan、一個 workstream = 一個 worktree workspace）

Herdr 的 worktree ↔ workspace 一對一，checkout 放在 `~/.herdr/worktrees/<repo>/<branch>`。

1. **建立**（一條指令同時建 worktree、workspace、root pane）：

   ```bash
   herdr worktree create --cwd <repo根目錄> --branch agent/<分類>/<任務> --label "<分類>/<任務>" --no-focus
   ```

2. **在 root pane 設角色並啟動 peer**（root pane 就是可用 shell，不需再 split）：

   ```bash
   herdr pane run <root_pane_id> "export HERDR_ROLE=peer"
   herdr agent start peer1 --kind Codex --pane <root_pane_id> -- --model opusplan
   ```

   **模型一律明寫**：不帶 `--model` 會繼承 `~/.Codex/settings.json` 的全域 `model`，而那個值隨任何 session 的 `/model` 改寫（why §8）。
3. **派工**：SendMessage 交付目標、範圍、驗收標準、effort/時間預算、「milestone 完成 SendMessage 回報 lead」，並告知 advisor 的存在（見 Advisor 5、6；workstream 完全不涉及架構灰色地帶時可省略）。**Milestone 切成可獨立合併的小塊**讓 lead 增量合併；判斷基準是「分支活多久、跟 main 差多少」，一個本來就短的 workstream 一次做完也合理（why §8）。**回報 milestone 之後凍結，直到 lead 回覆**：不改工作區檔案、不 commit，可以規劃下一個 milestone。
4. **收尾**（順序固定）：lead review → merge 進 main → 清理：

   ```bash
   herdr worktree remove --workspace <workspace_id>   # 移除 worktree 並關閉 workspace
   git branch -d agent/<分類>/<任務>                   # remove 不會刪 branch，必須手動
   ```

   merge 前不 remove；`--force` 只在確認變更已無價值時用。

## Gemini（`agy`，草稿與多模態專用，不做核心正確性工作）

`agy`（Antigravity CLI）能跑 Gemini、Codex、GPT-OSS（`agy models` 查清單），這裡只用它跑 Gemini。原則：**Gemini 出草稿或做分析，Codex 校對定稿**（why §9）。

**觸發是機械的，不靠當下心情**：任務輸入裡有截圖、圖片、影片或要做 UI 視覺比對，就先過 Gemini——subagent 讀不到圖，這不是省錢問題。

1. **預設是 headless，不開 pane**（2026-09-05 實查，`agy -p` 就是非互動模式）：

   ```bash
   agy -p "<prompt>" --model gemini-3.8-flash-medium          # 一次性草稿/分析
   ```

   **權限陷阱**：headless 模式無法跳權限提示，需要工具權限時會**靜默 auto-deny、輸出一行 `no output produced`、而且 exit code 仍是 0**。所以唯讀分析一律**把檔案內容內嵌進 prompt**，別讓它自己去讀——不需要工具就不會撞權限，也不必為了一次 review 開 `--dangerously-skip-permissions`。真的需要它自己動手時才加該旗標，並且配 `--sandbox`。

2. **要多輪對話才開 pane**：

   ```bash
   herdr pane split --current --direction right --cwd "$PWD" --no-focus
   herdr agent start gem1 --kind agy --pane <回傳的pane_id> -- --model gemini-3.8-flash-medium --effort medium
   herdr pane rename <pane_id> gem1
   ```

   需直接改檔且要平行時改用 Peer 的 `herdr worktree create`，root pane 裡把 `--kind Codex` 換成 `--kind agy -- --model ...`，收尾比照 Peer。
3. **模型/effort**：機械性初稿 → `gemini-3.8-flash-medium` 或 `-low`；多模態分析或需較強推理的單次任務 → `gemini-3.1-pro-high`。不確定從 Flash medium 開始，不預設上 Pro。清單會變，派工前 `agy models` 對一次（2026-09-05 實查：Flash 已到 3.8）。
4. **派工訊息必含**：目標、範圍、**明確要求輸出是草稿/分析而非最終定案**、交回後由誰校對。
5. **收尾**：headless 沒有收尾；開了 pane 的，草稿交回並校對完就關閉，worktree 形式比照 Peer。

## Codex（`codex exec`/`codex review`，headless、不佔版面）

Codex CLI（OpenAI，ChatGPT 帳號登入）不用開 pane（why §10）。

1. **呼叫**：

   ```bash
   codex exec "<prompt>"                          # 一次性非互動任務
   codex review --uncommitted                       # 審查未提交的變更
   codex review --base main                         # 審查對某個 base branch 的差異
   codex review --commit <sha>                      # 審查特定 commit
   ```

   需要平行且會改檔的較長任務，才比照 Peer 開 worktree，root pane 裡 `herdr agent start <name> --kind codex --pane <id>` 走互動模式。
2. **terminal/shell 密集的任務預設就派 Codex**，不要因為 subagent 比較順手而繞回去：why §10 的實測是 77.3% vs 65.4%、token 少 3–4 倍，那是路由理由，不是備案。`codex review` 則與 fresh subagent **兩者都跑**，同一原則（diff-only、不塞 spec）適用，交叉比對。
3. **版本陷阱**：看到 `unknown variant 'max', expected one of ...` 或 `The 'gpt-5.6-sol' model requires a newer version of Codex`，先 `codex update` 再重跑，不要當成帳號或網路問題。
4. **派工訊息必含**：目標、範圍、明確要求輸出是分析/審查結果、交回後由誰校對。Codex 的產出不直接當最終定案，除非本來就是 review：review 的結論可直接採用，採不採用是 lead 或 peer 的判斷。

## 資源上限（硬性）

- 每個 tab ≤ **6** panes、每個 workspace ≤ **10** tabs、workspaces ≤ **10**（含 worktree workspaces）。
- 分割前先數：`herdr pane list --workspace "$HERDR_WORKSPACE_ID"`。pane 滿 → 進對應分類 tab；全滿 → 等現有 peer 收尾，不硬開。

## 分割與等分策略（tab 內）

- 先直切成欄（`--direction right`），滿 **3 欄**後才在欄內往下疊（`--direction down`）。往下疊時挑列數最少的欄，同列數挑最左邊（why §13）。
- **每次分割後必須等分**：`herdr pane layout` 取得各 pane 尺寸，`herdr pane resize --direction <邊> --amount <比例>` 把各欄調成等寬、欄內各列等高。resize 校正不可省略。

## 監控與卡點

- pane 裡的 agent 用 `herdr agent wait <name> --until blocked --timeout 300000` 監控。
- blocked 時 `herdr agent read <name> --source recent-unwrapped --lines 60` 讀出對話框，**問使用者，不代答**。
- `--until blocked` 偵測不到 API 重試迴圈；長時間沒變化加用 `herdr agent read <name> --source visible` 看 `529 Overloaded`/`Retrying`，處理見 Advisor 的降級。
- 一律 `--no-focus`；不關不是自己建立的 pane/tab/workspace。
- **失控 agent 的中止順序固定**：`herdr agent send-keys <name> esc` → 仍無回應就 `herdr worktree remove --workspace <workspace_id> --force`（peer）或 `herdr pane close <pane_id>`（純 pane）→ 最後 `git branch -d`（明顯無價值時 `-D`）。跳過前面步驟直接砍 worktree，容易把還沒 push 的進度丟掉。

## 派工日誌（自動記錄派出，手動記錄結果）

日誌是專案根目錄的 `.dispatch-log.jsonl`（加進 `.gitignore`）（why §11）。

同一組 hook 裡還有一支 `~/.Codex/hooks/dispatch_routing_card.py`（`SessionStart`）：接線後會在 Herdr lead session 開頭注入一張約 20 行的路由卡，內容是預設路由與額度 fallback。理由在 why §14——本 skill 的 body 只有 3.7% 的 session 會載入，只寫在這裡的規則對其餘 96% 不存在。**卡片是摘要，不是備份**：任何需要超過一行才講得清的規則留在本檔，卡片只負責讓 lead 知道該來讀。兩者都改到時，卡片跟著本檔走。

派出那一半由 `~/.Codex/hooks/dispatch_ledger.py` 自動記（`settings.json` 的 `PostToolUse`，matcher `Agent|Task|SendMessage|Bash`，加上 `SubagentStop`；`async`；只在 `HERDR_ENV=1` 時寫）：

| 派工動作 | `route` |
|---|---|
| Agent tool | `subagent`（agent_type、model、isolation、agent_id） |
| SendMessage 給 advisor / peerN / gemN | `message`（`to`） |
| `herdr agent start advisor …` | `advisor` |
| `codex exec` / `codex review`，或 `herdr agent start … --kind codex` | `codex` |
| `herdr agent start … --kind Codex` / `--kind agy` | `peer` / `gemini` |
| 其他 `herdr agent start …` | `agent-start` |
| `herdr worktree create --branch …` | `worktree`（branch） |
| subagent 結束 | `subagent_stop`（用 `agent_id` 對回派出那一行） |

只認指令位置上的派工指令；`a && b` 逐段判斷，引號內的 `&&` 不算分隔（why §14）。

**兩支 hook 各查各的**，沒接上的那支等於不存在：

```bash
jq '.hooks | keys' ~/.Codex/settings.json          # 要同時看到 PostToolUse 與 SessionStart
jq '.hooks.PostToolUse[].hooks[].command' ~/.Codex/settings.json | grep dispatch_ledger
jq '.hooks.SessionStart[].hooks[].command' ~/.Codex/settings.json | grep dispatch_routing_card
```

沒接就照各自腳本開頭 docstring 的指令補（**lead session 自己改 `settings.json` 會被 classifier 擋，只能由使用者做**）。ledger 沒接上時手動補一行 `event: dispatch`；路由卡沒接上時，本檔的規則就只對載入了本 skill 的 session 有效——別在那個狀態下假設別的 session 也知道。

結果那一半手動，每個 workstream 收尾時補一行：

```bash
echo '{"ts":"2026-09-03T12:00:00Z","event":"outcome","task":"C4 collision + strafe","route":"peer","outcome":"merged 4de7016","rework":false}' >> .dispatch-log.jsonl
```

`rework: true` 代表產出被整段重寫。採用率、advisor 命中率、重做率都從這兩半用 `jq` 算。

Agent 那一行另外自動帶 `prompt_head`（第一行、100 字）與 `alt_route`（關鍵字提示：這個任務形狀比較適合哪個非 Codex 供應商）。**它們不參與派工判斷**，存在是因為 ledger 只記得贏家，「這筆是不是圖方便才給了 subagent」本來無從回答：

```bash
# 誤派候選：派給了 subagent，但形狀是 terminal 密集或多模態
jq -c 'select(.ts >= "2026-09-05" and .route=="subagent"
        and .alt_route != null and .agent_type != "reviewer")
       | {ts,task,alt_route,prompt_head}' .dispatch-log.jsonl
# 誤派率（分母卡同一個時間下界，並擋掉除以零）
jq -s '[.[] | select(.ts >= "2026-09-05" and .route=="subagent" and .agent_type != "reviewer")]
       | if length == 0 then null
         else (map(select(.alt_route != null)) | length) / length end' .dispatch-log.jsonl
```

三個限制條件都是必要的，少一個數字就是錯的：

- **`.ts >= "2026-09-05"`**——兩個欄位是那天才加的，更早的行沒有 `alt_route`，會被當成「路由正確」灌進分母。
- **`.agent_type != "reviewer"`**——路由表本來就要求對抗性 review 兩跑，所以每一筆 `reviewer` 都必然帶 `alt_route: "codex"`。那是合規，不是誤派；不排除的話這個比率永遠偏高，而且是系統性偏高，不是雜訊。
- **`if length == 0`**——ledger 還沒有 subagent 行時，除法會讓整條 `jq` 以 exit 5 中止。

`alt_route` 是啟發式關鍵字，仍會有其他偽陽性——它是**候選清單，不是判決**。連續看到同一種形狀被誤派，改的是路由表或路由卡，不是把關鍵字調鬆。

## 明確排除（現在這個規模不需要）

不加 latency SLA、agent mesh／群體通訊、遞迴 peer 階層、路由閘道（why §12）。peer 超過四五個再考慮任務狀態檔和合併佇列；有非工程的人要看進度再疊看板。

## 命名

- agent 固定名：`advisor`；peer 流水號 `peer1`、`peer2`…；Gemini 流水號 `gem1`、`gem2`…；Codex 互動 pane 流水號 `codex1`…（限 `[a-z][a-z0-9_-]{0,31}`，live 間唯一）。headless 的 `codex exec`/`codex review` 不佔名稱。
- 人看的標籤：tab 用分類、workspace 用 `<分類>/<任務>`、pane 用 `herdr pane rename` 標當前任務。
