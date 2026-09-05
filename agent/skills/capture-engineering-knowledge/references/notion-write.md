# Notion write recipes

Contents: coordinates · property schema · type mapping · dedup search · create · update · relation merge · body format

## Coordinates

- **Database** `Knowledge Nodes` — `https://app.notion.com/p/81ce36403d454415bb49229094a16c32`
- **Data source** (parent for new pages, and the SQL table name) — `collection://90d45015-eaa0-4ad3-a5e4-257c2c5f1ecf`

This is the canonical **Agent Knowledge OS** destination (v0.4, since 2026-09-03). If those ids fail, re-discover instead of guessing: `notion-search` for `Knowledge Nodes`, then read the `collection://...` url in its `<data-source>` tag.

**Never write to the legacy `Knowledge` data source** (`collection://a9417f21-96a4-408f-a701-d4cc4f43c321`). That was this skill's pre-v0.4 destination; it is now a **legacy/migration source only** — `Agent Knowledge Sync` reconciles its non-Superseded rows into `Knowledge Nodes` on its own, and a direct write there would create a duplicate the sync never merges. If `Knowledge Nodes` is unreachable, report the write failure instead of writing somewhere else.

## Property schema

Write property names exactly as spelled here — most are Chinese; this is the live schema, not a translation choice.

| Property | Type | How to write it |
|----------|------|-----------------|
| `名稱` | title | The page title. For concepts use the canonical form users say most often (`AST`, not `Abstract Syntax Tree`). |
| `Aliases` | text | Semicolon-separated **strict same-identity names only**: `Abstract Syntax Tree; 抽象語法樹`. Every alias must pass both identity gates in [concept-rules.md](concept-rules.md) (title replacement, question replacement). Never write inventory ids, topic keywords, comparison targets, related products, or search terms here. An empty `Aliases` is safer than a stuffed one. Separator is `;` — **never a comma** (comma-separated alias strings break exact-match dedup). |
| `描述` | text | One to two sentences, enough to decide from a list view whether to open the page. |
| `類型` | select | `Concept` · `Decision` · `Architecture` · `Pattern` · `Failure Lesson` · `Runbook` · `Skill` · `Prompt` · `Reference`. This skill only ever assigns the first six — see [type mapping](#type-mapping-path-a--os-type) below. Leave `Skill`/`Prompt` to whatever process actually captures reusable skills or prompts. |
| `狀態` | select | `Draft` · `Verified` · `Stale` · `Deprecated`. **This skill always writes `Draft`** on new pages — never `Verified`, even for a page that would have been `Curated` under the old schema. `Verified` is Agent Knowledge OS governance (Scheduled GPT), not a local-agent call. Set an existing **superseded** page's `狀態` to `Deprecated` when writing a `Supersedes` edge against it — that is the one case where this skill writes a status other than `Draft`, and only on the *other* page. |
| `信心` | select | `High` · `Medium` · `Low`. Optional — leave unset unless you have a concrete basis (a measured result, a sourced official doc, a real decision record). Never fabricate a confidence level to make the entry look more finished. |
| `輸入來源` | select | `Local Agent` · `Manual` · `Import` · `ChatGPT` · `Scheduled GPT`. Always `Local Agent` for a direct write from this skill. |
| `來源 Agent` | select | `Claude Code` · `Codex` · `ChatGPT` · `Scheduled GPT` · `Manual`. Set from the **actual runtime executing this capture** — `Claude Code` when this is Claude Code, `Codex` when this is Codex. Never hard-code `Claude Code` if a different runtime is actually running this skill. |
| `Agent Managed` | checkbox | `__YES__` for every write this skill makes, so Scheduled GPT knows it may verify, merge, stale-mark, or deprecate this node under OS governance. |
| `Source Ref` | text | Output of `scripts/provenance.py`, or the source page title when the origin is another Knowledge Nodes page. Short reference, not a citation list. |
| `最後整理` | date | Two keys: `"date:最後整理:start": "YYYY-MM-DD"` and `"date:最後整理:is_datetime": 0`. Set it whenever the knowledge can drift with version or environment. |
| `需重新整理` | checkbox | `__YES__` when the node's evidence still needs OS resolution before it can be trusted as-is (e.g. an evidence-sensitive claim written while `Source Ref`-only). `__NO__` (or omit) when the current verification state is adequate for a `Draft`. |
| `Projects` | relation → `Project Portfolio` | JSON array of page URLs. Resolve only when the project's exact `專案名稱` exists in Project Portfolio (`collection://2e620960-e4d3-8144-ba5e-000be9230073`) — query it, do not invent a project. No exact match → leave `Projects` empty rather than guessing or creating a portfolio entry. Multi-project knowledge lists several existing matches. See the merge gotcha below when updating an existing page. |
| `Related` | relation → self | JSON array of page URLs. See the merge gotcha below. |
| `Supersedes` | relation → self | JSON array of page URLs. Only for real replacement; set the superseded page's `狀態 = Deprecated`. |
| `Evidence` | relation → `Evidence/Claims` | **Do not write.** Resolving repository/file/commit provenance into typed OS Evidence is Scheduled GPT's job, not this skill's — writing here would be exactly the fabrication the OS boundary exists to prevent. |
| `Canonical URI` | url | **Do not write.** OS-level identity plumbing outside this skill's scope. |
| `標籤` | multi_select | Optional freeform categorization (`Agent` · `RAG` · `MCP` · `Architecture` · `API` · `Learning` · `Operations`). Not part of this skill's required contract — add it only when a tag obviously fits, never force one. |
| `建立時間`, `最後編輯` | created_time / last_edited_time | **Read-only.** Never attempt to write them. |

## Type mapping: Path A → OS type

Path A's engineering-knowledge shapes (see [capture-rules.md](capture-rules.md)) map onto the OS `類型` select — pick the smallest accurate type, never the most impressive-sounding one:

| Path A shape | OS `類型` |
|--------------|-----------|
| Decision (chose A over B) | `Decision` |
| Finding, Research, or Constraint | Smallest accurate fit among `Reference` · `Pattern` · `Decision` · `Architecture` · `Failure Lesson` · `Concept` — judge by what the page actually establishes, not by which sounds most authoritative |
| Incident | `Failure Lesson` **only when** Context, Failed Assumption, Observed Failure, Root Cause, and Generalized Lesson are all evidenced in the body. Otherwise write it as a `Draft` `Reference` or `Pattern` (whichever fits) rather than overclaiming a fully-evidenced failure lesson |
| How-to | `Runbook` |
| Concept (Path B) | `Concept` |

## Dedup — candidates first, then identity

Two stages, and the distinction is the whole point: search produces **candidates**; only a normalized exact match establishes **identity**.

### Stage 1 — gather candidates

1. **Semantic sweep** — `notion-search` with the term. Catches near-matches and related engineering pages worth linking.
2. **Alias sweep** — SQL over the data source, run once per variant (abbreviation, spelled-out form, Chinese term), lowercased and `%`-wrapped:

```sql
SELECT "名稱", "Aliases", "類型", "Projects", url
FROM "collection://90d45015-eaa0-4ad3-a5e4-257c2c5f1ecf"
WHERE lower("名稱") LIKE ? OR lower("Aliases") LIKE ?
```

Both tools over-match by design: `%rag%` hits `GraphRAG`, `%mcp%` hits `FastMCP`, `%flow%` hits `Workflow`. A hit is a lead, never a verdict.

### Stage 2 — decide identity

`normalize(s)` = lowercase → trim → collapse internal whitespace runs to a single space.

1. Normalize the query term.
2. If it equals `normalize(Name)` → same item → **update**.
3. Otherwise split `Aliases` into individual aliases and normalize each. Split on `;`; **also split on `,`** — read-side tolerance, since real alias names never contain commas. `scripts/alias_check.py` splits the same way.
4. If it equals any single alias exactly → same item → **update**.
5. Otherwise → **not a duplicate**, even when one string contains the other. Create the new page and treat the near-match as a `Related` candidate, not a merge target.

`python scripts/alias_check.py identity "<term>" --name "<Name>" --aliases "<Aliases>"` executes exactly this procedure and prints `UPDATE` or `CREATE` — use it whenever the verdict is not obvious at a glance.

| Query | Candidate surfaced | Identity? | Action |
|-------|--------------------|-----------|--------|
| `abstract syntax tree` | `AST`, alias `Abstract Syntax Tree` | exact alias | update `AST` |
| `cicd` | `CI/CD`, alias `CICD` | exact alias | update `CI/CD` |
| `rag` | `GraphRAG` | substring only | create `RAG`; `GraphRAG` is a `Related` candidate |
| `mcp` | `FastMCP` | substring only | create `MCP`; `FastMCP` is a `Related` candidate |
| `flow` | `Workflow` | substring only | create; link if genuinely related |

Silently merging on a substring is worse than a duplicate: it buries a distinct concept inside an unrelated page, and nothing in the database records that it happened.

Never create project-suffixed variants such as `Neo4j - SinoCloudChat`. That is a real duplicate — identity is decided on the base name, and the project belongs in `Projects`.

## Create

`notion-create-pages` with the data source as parent:

```json
{
  "parent": { "type": "data_source_id", "data_source_id": "90d45015-eaa0-4ad3-a5e4-257c2c5f1ecf" },
  "pages": [{ "properties": { "名稱": "...", "類型": "Concept", "狀態": "Draft", "輸入來源": "Local Agent", "來源 Agent": "Claude Code", "Agent Managed": "__YES__" }, "content": "..." }]
}
```

Do not put the title in the body — it comes from `名稱`.

## Update an existing page

- **Properties** — `notion-update-page` with `command: "update_properties"`. Omitted properties stay unchanged.
- **Append a section** — `command: "insert_content"`, `position: {"type": "end"}`. This is the normal way to add a new "為什麼我會遇到它" paragraph for a second project.
- **Targeted edit** — `command: "update_content"` with `content_updates` search-and-replace pairs. Prefer this over `replace_content`; a full replace risks deleting content another agent added.

Preserve what is already there. GPT curates these pages afterwards, so never strip a TL;DR, a whitened explanation, or existing RAW technical detail while adding to a page.

## Relation merge gotcha

`Related`, `Supersedes`, and `Projects` writes **replace the entire array**. To add one link:

1. `notion-fetch` the page and read its current array for that property.
2. Union the existing URLs with the new one.
3. Write the full merged array back.

Skipping step 1 silently deletes every existing link on that page — including every existing `Projects` entry when you meant to only add one.

`Related` is a one-way self-relation, so a link only shows on the page you wrote it to. When two-way navigation is worth having — and for Concept ↔ Engineering-Knowledge pairs it usually is — repeat the merge on the other page.

`Related` must be **semantically meaningful**: a navigation-worthy knowledge relationship. Do not use it for bookkeeping links — an import-ledger or inventory page that merely records "this page was processed in batch X" belongs in `Source Ref` / provenance, not in `Related`.

## Body format

Body content is Notion-flavored Markdown. Headings, lists, and fenced code work as expected. Before writing tables, callouts, toggles, or mentions, fetch `notion://docs/enhanced-markdown-spec` with `notion-fetch` rather than guessing the syntax.

Keep bodies information-dense but bounded: reference paths and commits instead of pasting source files, directory trees, or whole ADR copies.
