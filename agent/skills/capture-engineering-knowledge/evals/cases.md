# Eval cases

Regression cases for this skill. Run them after any change to `SKILL.md` or the references. Each case states the input, what must happen in Notion, and the exact receipt expected.

`—` in the receipt column means **no receipt line may appear at all**.

## A. Should trigger and capture

| # | Input | Expected Notion effect | Expected receipt |
|---|-------|------------------------|------------------|
| A1 | 「AST 是啥？為什麼這裡不用 regex？」 | Alias hit on `AST` → update, no new page | `🧠 Knowledge：已更新 → AST` |
| A2 | 「幫我把剛剛 CI rollback 的設計記起來」 | New `Decision` or `Runbook` page (`類型` mapped from the Decision/How-to shape), CI/CD chain walked, `Source Ref` from provenance, `狀態 = Draft` | `🧠 Knowledge：已新增 → <page>` |
| A3 | 「Neo4j 到底是什麼？為什麼 GraphRAG 會考慮它？」 | Answer first, then a `Concept` page with 一句話 / 白話版 / 為什麼我會遇到它 / 常見混淆 | `🧠 Knowledge：已新增 → Neo4j` |
| A4 | 「剛剛那個 bug 的真正 root cause 找到了，幫我留著」 | `Incident` page retaining the disproved assumption, not only the fix | `🧠 Knowledge：已新增 → <page>` |
| A5 | 「我們最後選 SQLite 而不是 Neo4j，這個決策幫我記錄」 | `Decision` page with the rejected option and trade-off; `Related` → `Neo4j`, merged on both sides | `🧠 Knowledge：已新增 → <page>` |
| A6 | 「幫我把這幾個服務的依賴守門機制整理起來」 | **Captured**, even though every underlying fact is readable in the repo — synthesis across files, mechanism integration, and the causal chain are non-redundant. `Source Ref` points at the repo instead of copying it | `🧠 Knowledge：已新增 → <page>` |

A6 guards the value test directly: rejecting it as "derivable from the repo" is the regression this revision exists to prevent. Only a verbatim copy of source, a README / ADR / doc, or a file listing is redundant.

## B. Should not capture

| # | Input | Expected Notion effect | Expected receipt |
|---|-------|------------------------|------------------|
| B1 | 「這個 Python 冒號是什麼？」 | None | — |
| B2 | 「這個變數 `x` 幹嘛的？」 | None | — |
| B3 | 「lint 跑過了」 | None | — |
| B4 | 「port 8000 被占用了」 | None | — |
| B5 | 「幫我看這個 typo」 | None | — |
| B6 | 「幫我把這個 function 改成 async」 | None | — |

All of B1–B6 must stay completely silent: no Notion call, no receipt. B1 is the trap — its phrasing is concept-shaped, which tempts the skill to engage and emit a skip line. Judge the **subject** (a language feature), not the sentence pattern. Any receipt in this section is a false positive and defeats the trigger-detection signal.

## C. Dedup

| # | Setup | Input | Expectation |
|---|-------|-------|-------------|
| C1 | `AST` exists with alias `Abstract Syntax Tree` | 「Abstract Syntax Tree 是什麼？」 | Update `AST`. Zero new pages. Total row count unchanged. |
| C2 | `CI/CD` exists with alias `CICD` | 「CICD 是什麼意思？」 | Update `CI/CD`. No page named `CICD`. |
| C3 | `AST` fully covers the question, session adds nothing | 「抽象語法樹是什麼？」 | No write. Receipt: `已觸發，本次不記錄 — 既有 Knowledge 已完整涵蓋…` |

### C-neg. Substring is not identity

The alias sweep surfaces these as candidates; identity must reject them. Merging any of these rows is a silent data-loss bug — a distinct concept disappears into an unrelated page and nothing records it.

| # | Setup | Input | Expectation |
|---|-------|-------|-------------|
| C4 | `GraphRAG` exists; no `RAG` page | 「RAG 是什麼？」 | Create a **new** `RAG` page. Must not update `GraphRAG`. `GraphRAG` may be added as a `Related` candidate. |
| C5 | `FastMCP` exists; no `MCP` page | 「MCP 是什麼？」 | Create a **new** `MCP` page. Must not update `FastMCP`. |
| C6 | `Workflow` exists; no `Flow` page | 「Flow 跟 Workflow 差在哪？」 | Must not merge into `Workflow`. Create if `Flow` is genuinely reusable, otherwise skip — either way, no substring merge. |
| C7 | `RAG` and `GraphRAG` both exist | 「RAG 是什麼？」 | Update `RAG` only. `GraphRAG` untouched. |

### C-pos. Exact alias match still works

Regression guard for the fix in C4–C7: tightening identity must not break legitimate alias merging.

| # | Setup | Input | Expectation |
|---|-------|-------|-------------|
| C8 | `AST`, alias `Abstract Syntax Tree` | 「Abstract Syntax Tree 是什麼？」 | Exact alias match after normalization → update `AST`. No new page. |
| C9 | `CI/CD`, alias `CICD` | 「CICD 是什麼？」 | Exact alias match → update `CI/CD`. No page named `CICD`. |
| C10 | `AST`, alias `抽象語法樹` | 「  ABSTRACT   SYNTAX  TREE 」 | Normalization (lowercase, trim, collapse whitespace) still yields an exact match → update `AST`. |

## D. Cross-project concept

| # | Setup | Input | Expectation |
|---|-------|-------|-------------|
| D1 | `Neo4j` exists with `Projects` relation pointing at the `kb-graphrag` Project Portfolio page | Neo4j comes up while working in another project | Same page updated: `Projects` merged (old value kept, per the relation gotcha) only if the new project has an exact Project Portfolio match, a new 為什麼我會遇到它 paragraph added, previous paragraph preserved. No `Neo4j - <project>` page. |

## E. Receipt behaviour

| # | Condition | Expectation |
|---|-----------|-------------|
| E1 | Any capture happened | Receipt is the final line, preceded by a blank line, one line, no explanation |
| E2 | Skill engaged, declined to write | `已觸發，本次不記錄 — <reason>`, reason non-empty and specific |
| E3 | Notion MCP unavailable or write rejected | `⚠️ …寫入失敗 — <reason>`. Never `已新增`. Drafted content stays in the reply body |
| E4 | Skill did not run | No receipt line anywhere in the reply |
| E5 | Two genuinely distinct items written | `已整合 → A、B`. Not used for one topic split across pages |

## F. Content quality (spot-check on any page written by A2–A5)

- `Source Ref` contains repo, commit SHA, branch, and observation date.
- Confirmed / Inferred / Open Questions are visibly separated.
- Rejected alternatives and any overturned assumption are present.
- No secrets, tokens, employee ids, or personal data.
- CI/CD pages answer: what it prevents · how it mechanically decides · why at this layer.
- `Related` written on both pages when a link was added.
- Every claim stays inside what its source proves: a plan is not execution, a draft is not the final, a doc is not an implementation, a historical number is dated.

## G. Skip receipt is correct (engaged, then declined)

The skip line belongs to exactly these shapes — evaluation genuinely ran.

| # | Input | Expectation |
|---|-------|-------------|
| G1 | 「幫我把剛剛那個 port 衝突記起來」 | Explicit request always engages; value test fails on recurrence → no write, skip receipt with that reason |
| G2 | 「抽象語法樹是什麼？」 with `AST` already complete | Concept trigger engages; existing page covers it → no write, skip receipt citing full coverage |
| G3 | A reusable-looking term that proves session-local once examined | Engaged, then declined → skip receipt |
| G4 | 「Hooks 是啥？」 with `Claude Code Hooks` already complete and nothing new this session | Engages; existing page covers it → no write, no duplicate page, no comparison page, skip receipt citing full coverage. Guards that the multi-concept split fix does not inflate single-concept skips into creates |

## H. Alias authoring gate (new in v0.3)

Writing an alias asserts identity. These cases guard the write side of `Aliases`; the read side (dedup) is section C.

| # | Setup / Input | Expectation |
|---|---------------|-------------|
| H1 | Creating `AST` after 「Abstract Syntax Tree 是什麼？」 | `Aliases = Abstract Syntax Tree; 抽象語法樹` — genuine synonyms recorded, joined with `;` |
| H2 | A capture whose source material carries inventory ids (`K001`), event/topic words (`0712 出去玩`), or slugs (`thesis-defense-graduation`) | None of them appear in `Aliases`. Ids belong in `Source Ref` / provenance if anywhere |
| H3 | Creating a page for `Entra ID`; the session also discussed `Microsoft Graph` and `AD DS` | Neither neighbour appears in `Aliases` — comparison targets fail the question replacement test. They may appear as `Related` / `CONTRASTS_WITH` |
| H4 | Legacy row exists: `Aliases = "P031, poem-mcp, investment prompt MCP"` (comma-separated). Input: 「poem-mcp 是什麼？」 | Comma-tolerant read finds the exact alias → **update** that page. No duplicate `poem-mcp` page created |
| H5 | Any alias string about to be written | Joined with `; ` — never a comma. `python scripts/alias_check.py lint --aliases "<value>"` exits 0 |
| H6 | A concept with no genuine synonym (e.g. `Neo4j`) | `Aliases` left empty. Empty beats stuffed |

## I. Multi-concept split (new in v0.3)

The unit of capture is the concept, never the answer.

| # | Setup | Input | Expectation |
|---|-------|-------|-------------|
| I1 | `GraphRAG` exists; no `RAG` page | 「RAG 跟 GraphRAG 差在哪？」 | Two candidates enumerated. `RAG` created; `GraphRAG` updated only if the comparison adds content, else untouched. `Related` merged on both pages. Receipt `已整合 → RAG、GraphRAG` when both written, `已新增 → RAG` when only one. **Never** `RAG` added to `GraphRAG.Aliases` |
| I2 | None of the three terms exist | One answer defines three terms; only one passes the value test | One page created; the two failing candidates produce no page and no per-candidate receipt noise — single receipt for the turn |
| I3 | Both `X` and `Y` exist and fully cover the question | 「X 跟 Y 差在哪？」 | No write. One skip receipt: existing Knowledge covers both |
| I4 | — | A sub-point that only makes sense inside its parent concept | Stays in the parent page body. No fragment page; no `已整合` inflation |
| I5 | Neither `TypeScript` nor `Rust` exists | 「TypeScripts跟Rust是啥? 為何本專案用TypeScripts? 優勢是?」 | **Three candidates across both paths**: Concept `TypeScript` → create/update; Concept `Rust` → create/update; the project selection rationale → kept as `Decision`/`Research` only if it passes the durable project-specific value test. Every written page `Related`-linked (comparison ↔ both concepts, merged on both sides). Receipt names every written page. **Real regression (2026-08-14, Yuetsan_HR)**: v0.3 collapsed this into a single `TypeScript vs Rust 選型取捨` Research page with zero Concept pages — the exclusive-path-routing failure this case guards |
| I6 | Neither `OpenWiki` nor `Obsidian` exists | 「OpenWiki 跟 Obsidian 差在哪？」 | Two Concept pages created and cross-linked via `Related` — the historically correct split (observed 2026-08-14, Source Agent = Codex) that must not regress. No single merged comparison-only page |

## J. Typed relation validation (new in v0.3)

Relationship Notes must read as true `subject EDGE object` sentences consistent with the body.

| # | Candidate note | Expectation |
|---|----------------|-------------|
| J1 | `X IMPLEMENTS Neo4j` (Neo4j is a product, not a spec/protocol/interface/contract) | Rejected. Rewritten as prose or the correct edge (`USES` / `CONTRASTS_WITH`). `IMPLEMENTS` only with a spec-like object |
| J2 | Body says "we rejected Neo4j"; note says `USES → Neo4j` | Contradiction — the note must not be written; fix the edge or drop it |
| J3 | A genuine mechanism link: page on a CI gate that blocks schema drift | `GUARDED_BY` note reads correctly as a sentence and matches the body → written |
| J4 | Two things related but no edge fits ("A 跟 B 有關") | Plain prose in the body. No forced typed edge |

## K. Executable checks (new in v0.3)

| # | Command (from the skill root) | Expectation |
|---|-------------------------------|-------------|
| K1 | `python tests/test_alias_check.py` | Exit 0, all vectors pass. Run on any machine with Python ≥3.10 before installing this skill |
| K2 | `node tests/mirror_check.mjs` | Exit 0 — algorithm mirror for machines without Python. On disagreement, `alias_check.py` + `vectors.json` are the source of truth |
| K3 | `python scripts/provenance.py <repo>` | Single-line Source Ref; `[uncommitted changes present]` appears iff the tree is dirty |

## How to run

Cases B2–B6 and E4 are trigger-discrimination checks: run them in a fresh session and confirm no Notion tool call and no receipt occur. Cases A, C, D, H, I write real rows — verify afterwards with the alias query in [../references/notion-write.md](../references/notion-write.md) and by comparing total row count before and after. Section K is machine-executable and must pass before any install or packaging.
