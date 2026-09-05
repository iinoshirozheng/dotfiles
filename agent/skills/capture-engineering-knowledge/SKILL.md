---
name: capture-engineering-knowledge
description: Capture durable engineering knowledge and reusable technical concepts from a working session into the personal Notion Knowledge database, with alias-aware dedup, provenance, and a visible capture receipt. Use when the user explicitly asks to save something ("capture this", "把剛剛這個記起來", "存進 knowledge", "這個決策記一下", "留著"), and also right after answering a reusable technical concept question ("X 是什麼", "這啥", "白話解釋 X", "X 跟 Y 差在哪", "我看不懂 X", "為什麼要用 X"), or when the session produces an architecture decision, technology selection, measured finding, incident root cause, constraint or anti-refactor rule, CI/CD or DevOps guardrail mechanism, reusable how-to, or a conclusion that overturns an earlier belief. Do not engage at all — no evaluation and no receipt — for basic language syntax, the meaning of a local identifier, single error codes, routine lint/test output, transient environment noise, or ordinary code edits that carry no durable lesson.
---

# Capture Engineering Knowledge

Write session-generated engineering knowledge into the Notion `Knowledge Nodes` database — the Agent Knowledge OS canonical store — as a local-agent write (`輸入來源 = Local Agent`, `來源 Agent` set from the actual runtime, `Agent Managed = true`), then report a one-line receipt.

This skill is the sole authority for writes into the personal `Knowledge Nodes` database. Generic Notion documentation or capture skills (e.g. a workspace plugin's knowledge-capture with its own wiki templates and destination search) target arbitrary workspaces and carry none of this database's dedup, alias, provenance, or receipt contracts — when both could apply, follow this skill and do not delegate the write. Never fall back to the legacy `Knowledge` data source (pre-v0.4) — see [references/notion-write.md](references/notion-write.md).

## MEMORY.md vs Notion — pick the cheaper store first

Not everything worth remembering belongs here. Before running the workflow below, ask: does this need to be read by another runtime (Codex, ChatGPT / Scheduled GPT) or another project, or does it need Agent Knowledge OS governance (dedup, evidence grounding, Draft→Verified promotion)? If not — if it is purely a personal preference or a Codex-only workflow habit scoped to this user's own way of collaborating — it belongs in Codex's own `MEMORY.md` system instead. That store is already loaded every session at no extra cost; this skill's Notion round-trip (tool-schema load, search, fetch, create/update) is the expensive path and should be reserved for knowledge that actually needs cross-agent or cross-project reach. When genuinely unsure, default to `MEMORY.md`.

## Two capture paths

| Path | Trigger | Default Status |
|------|---------|----------------|
| **A. Engineering Knowledge** | Decision, Finding, Incident, Constraint, Research, How-to — explicit user request, or a session outcome clearly worth keeping | `狀態 = Draft` |
| **B. Concept / Glossary** | User asks what a reusable technical term is or how it differs from another | `狀態 = Draft` |

Every local write lands as `Draft`, regardless of how solid or sourced it is. `Verified` is Agent Knowledge OS governance (Scheduled GPT), never a call this skill makes — see [references/notion-write.md](references/notion-write.md).

Path B runs **after** answering normally. Never delay, shorten, or rewrite the answer for the sake of capture.

## Workflow

1. **Read the rules for every path in play** — [references/capture-rules.md](references/capture-rules.md) for A, [references/concept-rules.md](references/concept-rules.md) for B. **The paths are not exclusive**: a mixed question (「X 跟 Y 是啥？為何本專案用 X？」) carries Path B candidates (the concepts) *and* a Path A candidate (the project decision) in the same turn — read both files. Read [references/notion-write.md](references/notion-write.md) before any Notion write.
2. **Enumerate the candidates, then apply the value test** (below) **to each one separately.** One answer can carry several independently viable concepts — `X 跟 Y 差在哪` always names at least two. Enumerate **across both paths**: reusable terms the answer defined are Path B candidates even when the turn's headline outcome is a Path A page — a Research page about "why this project chose X over Y" sits on a different layer and never absorbs the `X` and `Y` concepts, and writing the comparison does not discharge them. Each candidate gets its own value test, its own dedup, and its own disposition; never bundle them into one page or one verdict. If every candidate fails, stop and emit the skip receipt — do not create a page.
3. **Search for duplicates** — always by `Name` *and* `Aliases`, covering abbreviation, full form, and Chinese name. Search returns **candidates**; identity is decided only by a normalized exact match against `Name` or a single listed alias. Substring overlap is not identity — `RAG` is not `GraphRAG`. For a deterministic verdict, run `python scripts/alias_check.py identity "<term>" --name "<Name>" --aliases "<Aliases>"`. Full procedure in [references/notion-write.md](references/notion-write.md).
4. **Collect provenance** — run `python scripts/provenance.py` from the repo under discussion to get the `Source Ref` string (repo, commit SHA, branch, date). Skip only when the knowledge has no repo (e.g. a pure concept).
5. **Write** — create or update the page. Fill `名稱`, `Aliases`, `描述`, `類型` (mapped per [references/notion-write.md](references/notion-write.md)), `狀態 = Draft`, `Projects` only on an exact Project Portfolio match, `輸入來源 = Local Agent`, `來源 Agent` from the actual runtime, `Agent Managed = true`, `Source Ref`, `最後整理` when the knowledge can drift. Never write `Evidence` or `Canonical URI` — those are Agent Knowledge OS territory. Every alias written must pass the identity gates in [references/concept-rules.md](references/concept-rules.md) — an alias is a strict same-identity name, never a search keyword.
6. **Link** — add `Related` only for stable, navigation-worthy links, and write it on **both** pages (the relation is one-way). Use `Supersedes` only when a new conclusion actually replaces an older page; set the old page to `狀態 = Deprecated`. Typed edges (`USES`, `DEPENDS_ON`, `IMPLEMENTS`, `GUARDED_BY`, `CAUSED_BY`, `CONFIGURES`, `CONTRASTS_WITH`) go in the body's Relationship Notes, never as new database columns — and each one must read as a true `subject EDGE object` sentence per [references/capture-rules.md](references/capture-rules.md). No precise edge → plain prose, not a forced edge.
7. **Emit the receipt** as the last line of the reply.

## Value test

Capture only if **all three** hold:

- **Recurrence** — this will plausibly come up again in another session or another project.
- **Non-redundant / adds durable value** — the page must add something a copy could not. Never capture: raw source code, a copy of a README / ADR / official doc, or a file or directory listing. Do capture, even when every underlying fact is findable in the repo or the docs: architecture synthesis spanning several files, how mechanisms combine, why and the trade-off, personal learning context, why this concept surfaced in this project, a reusable mental model, comparisons, measured findings, overturned assumptions, and the full causal chain of a CI/CD guardrail. Point `Source Ref` back at the repo or doc instead of reproducing it.
- **Durability** — it survives today's context. Drifting facts still qualify *if* a reverify method and validity window are recorded.

Concept-shaped questions have one extra bar: the term must be **reusable across projects**. `AST`, `Reranker`, `Deployment Slot` pass; a local function name, a one-off error code, or basic language syntax fail.

## Hard exclusions

Never write: API keys, tokens, passwords, SSH credentials, private keys, connection secrets, employee IDs, personal data, or raw sensitive payloads. Redact and keep the engineering lesson instead.

Everything else technical is in scope. Architecture, CI/CD rules, scanner mechanisms, pipeline topology, deployment design, and code structure are **normal engineering knowledge** — do not abstract them into uselessness because the project belongs to a company, and do not turn a capture into a security review.

## Knowledge Receipt (mandatory)

When this skill runs, the reply's **last line** is exactly one of these. Leave a blank line before it. One line, no explanation, no reasoning.

```
🧠 Knowledge：已新增 → <Page Name>
🧠 Knowledge：已更新 → <Page Name>
🧠 Knowledge：已整合 → <Page A>、<Page B>
🧠 Knowledge：已觸發，本次不記錄 — <短原因>
⚠️ Knowledge：已觸發，但 Notion 寫入失敗 — <短原因>
```

Rules:

- `已整合` only when several genuinely distinct items were written. Never split a page to make the receipt look busier.
- A failed or partial write reports the failure line. Never claim success that did not happen.
- `已觸發，本次不記錄` is reserved for three situations: (1) the user explicitly asked to capture but the value test failed; (2) a genuine reusable-concept trigger engaged and existing Knowledge already covers it with nothing new to add; (3) evaluation started and only then revealed the item should not be written. It is **not** the response to a question that should never have engaged the skill — basic syntax, a local identifier, an error code, or environment noise produce silence, not a skip line.
- **If this skill did not run this turn, print no receipt at all.** The receipt's absence is how the user detects that the skill never triggered — a decorative or habitual receipt destroys that signal.

## Reference map

| File | Read when |
|------|-----------|
| [references/notion-write.md](references/notion-write.md) | Before any search or write — database coordinates, property formats, dedup query, relation merge gotcha |
| [references/capture-rules.md](references/capture-rules.md) | Path A — type selection, page structure, CI/CD mandatory chain, evidence requirements, typed-edge validation |
| [references/concept-rules.md](references/concept-rules.md) | Path B — concept page structure, alias identity gates, multi-concept split, cross-project handling |
| [references/examples.md](references/examples.md) | Worked create / update / skip / split walkthroughs and receipt wording |
| [evals/cases.md](evals/cases.md) | Only when changing this skill — regression cases for trigger, dedup, alias hygiene, split, and receipt behaviour |
