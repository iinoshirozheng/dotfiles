# Worked examples

These shapes cover almost every real case: create a concept, update an existing one, stay out entirely, decline after engaging, fail to write, split a multi-concept answer, and lint aliases. Note the difference between the third and the fourth — one produces no receipt, the other produces a skip receipt.

## 1. Create a concept

**User:** 「Neo4j 到底是什麼？為什麼 GraphRAG 會考慮它？」

1. Answer the question properly first.
2. Value test: reusable across projects, appears in graph-retrieval work repeatedly → capture.
3. Dedup: SQL over `名稱` + `Aliases` for `neo4j`, `圖資料庫`, `graph database` gathers candidates. `Graph Database` may surface — it is a separate, legitimate concept, not an exact match, so it becomes a `Related` link rather than a merge target.
4. Write with `類型 = Concept`, `狀態 = Draft`, `Projects = [<kb-graphrag page url>]` if an exact Project Portfolio match exists, `輸入來源 = Local Agent`, `來源 Agent` from the actual runtime, `Agent Managed = true`. Aliases: only strict same-identity names — for `Neo4j` that is essentially none (`Neo4j Graph Database` fails the title replacement test: it narrows the referent toward the product category). Leave `Aliases` empty rather than stuffing it.
5. Body carries 一句話 / 白話版 / 為什麼我會遇到它 / 常見混淆 (`Neo4j ≠ GraphRAG ≠ Knowledge Graph`) / Related.
6. Merge `Related` on both this page and `Graph Database`.

```
🧠 Knowledge：已新增 → Neo4j
```

## 2. Update instead of duplicating

**User:** 「Abstract Syntax Tree 是什麼？」

The alias sweep surfaces the page named `AST`, and `abstract syntax tree` matches its alias `Abstract Syntax Tree` exactly after normalization — so this is the same item. Creating a second page is the failure mode this rule exists to prevent.

Update the existing page: append anything genuinely new (a clearer mechanism note, another project's angle), extend `Aliases` if a new spelling appeared **and it passes both identity gates**, add the new project to `Projects` (only on an exact Project Portfolio match, merged per the relation gotcha), refresh `最後整理`.

```
🧠 Knowledge：已更新 → AST
```

If the existing page already says everything and this session added nothing:

```
🧠 Knowledge：已觸發，本次不記錄 — 既有 Knowledge 已完整涵蓋，沒有新的可保存資訊
```

## 3. Stay out entirely — no receipt

**User:** 「這個 Python 冒號是什麼？」 · 「這個變數 `x` 幹嘛的？」 · 「port 8000 被占用了」

The phrasing is concept-shaped, but the subject is a language feature, a local identifier, or environment noise. Judge the subject, not the sentence pattern: the skill does not engage. Answer the question and stop — **no Notion call and no receipt**. That silence is exactly how the user confirms the skill is discriminating correctly, so a skip receipt here is a defect, not politeness.

## 4. Decline after engaging — skip receipt

**User:** 「幫我把剛剛那個 port 衝突記起來」

An explicit capture request always engages, so evaluation genuinely runs. The value test then fails on recurrence — a one-off port conflict teaches nothing durable — so nothing is written and the receipt says why.

```
🧠 Knowledge：已觸發，本次不記錄 — 一次性環境問題，沒有重用價值
```

## 5. Write failure

The Notion MCP server is disconnected, the database id 404s, or a property write is rejected. Report it — never dress a failure as success, and never silently drop the capture.

```
⚠️ Knowledge：已觸發，但 Notion 寫入失敗 — Notion MCP 未連線，內容未寫入
```

Keep the drafted content in the reply body so the user can retry or paste it manually.

## 6. Engineering knowledge, explicit request

**User:** 「幫我把剛剛 CI rollback 的設計記起來」

Explicit request, so no trigger judgement is needed. Choose the Path A shape first — a rollback *design* with rejected alternatives is `Decision`; a description of how the existing rollback mechanism works is `How-to`. Map the shape onto `類型` per [notion-write.md](notion-write.md#type-mapping-path-a--os-type): `Decision` stays `Decision`; `How-to` becomes `Runbook`.

Walk the CI/CD chain in [capture-rules.md](capture-rules.md): what it prevents, how it decides mechanically, which script implements it, what it rolls back to, how the previous good version is found, and what is *not* covered. Run `scripts/provenance.py` for `Source Ref`, set `狀態 = Draft`, link `Related` to the pipeline page and to `Deployment Slot`.

```
🧠 Knowledge：已新增 → SinoCloudChat｜Production Rollback 設計
```

## 7. Multi-concept answer — split, never alias-merge

**User:** 「RAG 跟 GraphRAG 差在哪？」 (`GraphRAG` page exists; no `RAG` page)

1. Answer the comparison properly first.
2. Enumerate candidates: the answer defined **two** concepts — `RAG` and `GraphRAG`. Each gets its own pipeline.
3. `RAG`: value test passes (cross-project, foundational). Dedup: `%rag%` surfaces `GraphRAG` — substring, not identity → **create** `RAG`.
4. `GraphRAG`: value test passes, dedup finds the existing page — this session's comparison adds a 常見混淆 angle → **update** it (append, preserving existing content).
5. Link the two with `Related` on **both** pages; the difference itself is the lesson, so each body carries a `CONTRASTS_WITH` note.
6. Two genuinely distinct pages were written:

```
🧠 Knowledge：已整合 → RAG、GraphRAG
```

If instead `GraphRAG` needed nothing new, only `RAG` is written and the receipt is `已新增 → RAG` — the untouched page never inflates the receipt.

**The forbidden shortcut**: adding `RAG` to `GraphRAG`'s `Aliases` "so the question finds it next time". That alias asserts the two are the same concept, silently swallows `RAG` forever, and is exactly the bug the identity gates exist to stop.

## 8. Alias lint — what gets rejected and why

Candidate aliases proposed for a thesis-derived How-to page:

| Candidate | Verdict | Why |
|-----------|---------|-----|
| `K001` | ✗ | Inventory id — names a ledger row, not the concept. Fails the question replacement test: 「K001 是什麼？」 is not answered by this page's topic. |
| `thesis-defense-graduation` | ✗ | Search keyword / slug, not a name anyone uses for the concept. |
| `口試流程` | ✓ (if the page is genuinely about that) | Established Chinese name for the same referent — passes both gates. |
| `Abstract Syntax Tree` on `AST` | ✓ | Spelled-out form, same referent, both tests pass. |

Mechanical check before writing: `python scripts/alias_check.py lint --aliases "K001; 口試流程"` flags the id pattern. The semantic gates (title / question replacement) remain your judgement.

## Receipt reminders

- Last line of the reply, blank line before it, one line only.
- Multiple genuinely distinct pages → `已整合 → A、B`. Never split one topic to fill it.
- **No receipt at all when this skill did not run.** Its absence is the user's trigger-detection signal.
