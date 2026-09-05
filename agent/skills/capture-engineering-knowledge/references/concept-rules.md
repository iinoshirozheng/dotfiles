# Path B — Concept / Glossary rules

Contents: trigger · what qualifies · multi-concept split · dedup and aliases · page structure · cross-project · linking

## Trigger and ordering

Concept-shaped questions: `X 是什麼？` · `這啥？` · `X 跟 Y 差在哪？` · `白話解釋 X` · `為什麼要用 X？` · `我看不懂 X` · any request for the definition, purpose, or distinction of a technical term.

Order is fixed: **answer the user normally first**, then evaluate and capture, then emit the receipt. Never ask permission to capture, never trim the answer to make room for it, never announce the capture mid-answer.

## What qualifies as a Concept

Qualifies — reusable across sessions and projects, and useful for understanding engineering systems: `AST`, `Reranker`, `Deployment Slot`, `Graph Database`, `RBAC`, `Architecture as Code`, `Policy as Code`, `Vector Index`, `Blue-Green Deployment`.

**Never engages the skill at all** — answer the question and stop; no evaluation, no Notion call, no receipt:

- Basic language syntax (`Python 的 : 是什麼`) — a language feature, not a reusable engineering concept.
- A local identifier (`這個變數 x 幹嘛的`) — meaningless outside this file.
- A one-off error code, a port conflict, or any transient environment condition.
- An abbreviation that only holds in the current conversation.

Question shape is not enough on its own: `這個變數 x 是什麼？` is phrased like a concept question but its subject is session-local, so the skill stays out. Judge the **subject**, not the sentence pattern.

**Engages, then declines** — evaluation genuinely runs and produces a skip receipt:

- A term already fully covered by an existing page, where this session adds nothing new.
- A reusable-looking concept that turns out too narrow once examined.

Borderline reusable terms go to **skip**, not to create. A missing page costs one re-explanation; a flood of trivial pages destroys the database's signal.

## Multi-concept split

One answer often carries more than one candidate concept. `X 跟 Y 差在哪？` names at least two; an explanation that had to define three terms to make sense names three. The unit of capture is the **concept**, never the answer:

1. **Enumerate** every independently viable concept the answer actually explained. "Mentioned in passing" is not a candidate; "defined or distinguished" is. Mixed shapes count in full: 「X 跟 Y 是啥？為何本專案用 X？」 enumerates **three** candidates — Concept `X`, Concept `Y` (this path), and the project's selection rationale (Path A, usually `Decision` / `Research`). The Path A page being the turn's headline outcome never cancels the concept candidates.
2. **Run the full pipeline per candidate** — its own value test, its own dedup (Stage 1 + Stage 2), its own disposition: create, update, or skip. One candidate failing never drags the others down, and one passing never carries the others in.
3. **Connect, never merge.** Distinct concepts that belong together get `Related` links (written on both pages when navigation-worthy) and, when the difference itself is the lesson, a `CONTRASTS_WITH` note in the body. They are **never** compressed into one page via `Aliases` — an alias asserts same identity, and `X vs Y` questions exist precisely because X and Y are different things.
4. **Receipt reflects the aggregate**: one page written → `已新增` / `已更新`; two or more genuinely distinct pages written → `已整合 → A、B`; all candidates skipped after evaluation → one skip receipt naming the dominant reason.

Splitting has a floor: a sub-point that cannot stand alone as a reusable concept (it only makes sense inside the parent's page) stays inside the parent. Do not shave one concept into fragments to make the receipt look busy — that is the same defect as alias-merging, mirrored. The floor never demotes a cross-project reusable term: `TypeScript` and `Rust` are not sub-points of a `TypeScript vs Rust` comparison page — the comparison lives on a different layer (see Linking to engineering knowledge), and layers never absorb each other.

## Dedup and aliases

Before creating, search `Name` and `Aliases` for every variant — abbreviation, spelled-out form, Chinese term. The exact procedure is in [notion-write.md](notion-write.md); `scripts/alias_check.py` gives a deterministic verdict.

Identity requires a **normalized exact match** on `Name` or on one listed alias. These are the same item and must never become two pages:

- `CI/CD` = `CICD` = `Continuous Integration / Continuous Delivery`
- `AST` = `Abstract Syntax Tree` = `抽象語法樹`
- `Graph Database` = `Graph DB` = `圖資料庫`

These are **different** items despite the substring overlap, and merging them loses a concept:

- `RAG` ≠ `GraphRAG`
- `MCP` ≠ `FastMCP`
- `Flow` ≠ `Workflow`

Keep one canonical page per concept.

### Alias identity gates — writing an alias asserts identity

A search term is a way to **find** candidates; an alias is a claim that two names denote **the same concept**. Every alias you write must pass both gates:

1. **Title replacement test** — put the alias in place of `Name`: the page's referent and scope must not change at all.
2. **Question replacement test** — a user asking "〈alias〉 是什麼？" must be fully answered by *this* page, without drifting to a neighbouring, broader, narrower, or project-specific concept.

Never write into `Aliases`:

- **Inventory / ledger ids** — `P018`, `K001`, `T003`. They name a row in someone's intake ledger, not the concept.
- **Topic or context keywords** — a place, event, or project word that co-occurred with the concept (`東勢包棟`, `0712 出去玩`).
- **Comparison targets and neighbours** — `Microsoft Graph` is not an alias of `Entra ID`; `AD DS` is not either.
- **Products vs categories, components vs products** — `property graph database` is not an alias of `Neo4j`; `Chunk` is not an alias of `Chunking`.
- **Claims, symptoms, column names, env vars** — `fast_hashed_secret_key`, `OTEL_ENDPOINT` are implementation details, not names of the concept.

If no true alias exists, **leave `Aliases` empty** — an empty field is strictly safer than a stuffed one, because every entry widens what future dedup will treat as "the same page". Genuine synonyms (abbreviation, spelled-out form, established Chinese name) should absolutely be recorded — the gate filters what "genuine" means; it does not discourage real synonyms.

Mechanical hygiene (`;` separator, no ids, no duplicates) can be checked with `python scripts/alias_check.py lint --aliases "<Aliases>"`. The two replacement tests are semantic — they are your judgement, not the script's.

## Page structure

1. **一句話** — a short, precise, formal definition.
2. **白話版** — for a reader who can program but is not a specialist in this area. Use an analogy or an intuition, not a textbook paragraph.
3. **正式解釋 / How it works** — the actual mechanism, when it adds something beyond the one-liner.
4. **為什麼我會遇到它** — the concrete project and engineering situation that surfaced it. This is what makes the page yours rather than an encyclopedia entry.
5. **常見混淆** — what it is *not*, and how it differs from adjacent concepts. Example: `Neo4j ≠ GraphRAG ≠ Knowledge Graph`.
6. **Related** — neighbouring concepts and the engineering pages that use it.

Optional: a small example. Keep the whole page tight — an encyclopedia dump is not the goal.

## Cross-project handling

When an existing concept shows up in a different project:

1. Query Project Portfolio for an exact `專案名稱` match; if found, add it to `Projects` following the relation merge gotcha in [notion-write.md](notion-write.md) (fetch the current array, union, write back — never overwrite the existing entries). No exact match → leave `Projects` as-is rather than inventing a portfolio entry.
2. Append a new paragraph under **為什麼我會遇到它** describing this project's angle. Keep the previous project's paragraph.
3. Add any new `Related` links.
4. Refresh `最後整理` if the content changed materially.

Never create `Neo4j - SinoCloudChat`, `Neo4j (kb-graphrag)`, or any other project-scoped clone. One concept, one page, several projects.

If the existing page already covers this project's angle and the session adds nothing, do not write — emit the "已觸發，本次不記錄" receipt with that reason.

## Linking to engineering knowledge

Concepts and engineering pages are different layers:

- `Neo4j` → `Concept` — what the thing is.
- `kb-graphrag 為什麼不選 Neo4j` → `Decision` / `Research` — why this project did what it did.

Connect them with `Related`, written on both pages. Do not merge the two layers into one page: the concept must stay reusable when the decision is superseded.

## Status

Every concept page this skill writes gets `狀態 = Draft` — including a definition that is solid, well-understood, and reliably sourced. `Verified` belongs to Agent Knowledge OS governance (Scheduled GPT), never to a local write. If the definition is genuinely well-grounded, say so with `信心 = High` rather than reaching for a status this skill is not allowed to set.
