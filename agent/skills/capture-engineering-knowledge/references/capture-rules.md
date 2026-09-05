# Path A — Engineering Knowledge rules

Contents: type selection · page structure · what must survive · CI/CD mandatory chain · evidence and drift · evidence scope · relationship notes

## Type selection

These are the six Path A *shapes* — they decide page structure and what must survive. Each shape then maps onto the OS `類型` select per the table in [notion-write.md](notion-write.md#type-mapping-path-a--os-type); the shape and the `類型` value are not always the same word (e.g. an `Incident` shape usually becomes `類型 = Failure Lesson`, but only once fully evidenced).

| Shape | Use for | The thing that must not be lost |
|------|---------|--------------------------------|
| `Decision` | Chose A over B | Why **not** B, the trade-off, and the condition that would force a re-evaluation |
| `Finding` | Measurement, probe, observed system behaviour | The number **and** its validity range; especially results that overturn an assumption |
| `Incident` | Something broke | The assumption that was believed and later disproved, then the real root cause |
| `Constraint` | Deliberate inconsistency, version pin, environment limit, architecture invariant | Why it must stay, and what breaks if someone "tidies" it |
| `Research` | Selection comparison, experiment | The criteria and the evidence, not a link collection |
| `How-to` | A repeatable procedure with stable judgement calls | The failure mode it avoids and the pre-checks before dangerous steps |

## Concepts surfaced along the way

A Path A page often has to define or distinguish reusable technical terms — languages, tools, patterns — to make its point. Each such term is a **Path B candidate** with its own value test, dedup, and disposition per [concept-rules.md](concept-rules.md); writing the Decision / Research page does not discharge them. The layers stay separate and connect with `Related`: the engineering page answers 「這個專案為什麼這樣做」, the concept pages answer 「這個東西是什麼」. A comparison such as `TypeScript vs Rust 選型取捨` therefore normally coexists with `TypeScript` and `Rust` concept pages — never substitutes for them.

## Page structure

Include the sections that carry content; drop the ones that would be empty. Order matters — a reader should reach the point before the mechanism.

1. **TL;DR** — three to eight sentences: the problem, the conclusion, why it matters. Plain language before jargon.
2. **Context** — project, component, environment, what prompted this.
3. **What We Know** — split explicitly:
   - **Confirmed / Measured** — backed by codebase, CI config, a real run, an official source, or an actual decision.
   - **Inferred** — plausible, not yet verified.
   - **Open Questions** — still unknown.
4. **Why / Engineering Reasoning** — alternatives, trade-offs, why the rejected options were rejected, and how a wrong assumption got overturned.
5. **Mechanism / How It Works** — the actual flow and decision procedure, not just the outcome. Required for pipelines, guards, routing, and retrieval.
6. **Evidence & Reverify** — commit SHA, file or symbol paths, ADR / OpenSpec ids, CI job or config, test or scanner name, how to re-run, observation date, validity range.
7. **Applies / Invalidated When** — the conditions under which this holds, and what change forces re-verification.
8. **Relationship Notes** — typed edge candidates, validated per the rules below.
9. **RAW Technical Detail** — dense original technical content. Keep it. A later curator adds readability on the same page; it must not have to reconstruct evidence you deleted.

## What must survive a later rewrite

A curator or another model will rewrite these pages for humans. These items are the first to be smoothed away and the most expensive to lose — keep them verbatim:

- The **disproved assumption** and how it was disproved.
- **Identifying strings**: error text fragments, commands, flags, version numbers, trace ids. "It failed to connect" is not evidence.
- **Boundary conditions**: "only below version X", "staging only", "only with the reranker enabled".
- **Negative instructions**: "do not unify these", "do not query the database directly". Semantic inversion here is catastrophic.
- **Uncertainty markers** — inferred must not be rewritten as fact.
- **Pre-checks for dangerous operations** — dropping a precondition turns a safety procedure into an incident script.

## CI/CD and DevOps — mandatory chain

For any pipeline, gate, scanner, or deployment knowledge, do not stop at "CI blocks it". Walk the whole chain:

```
pipeline → gate → what it prevents → why it exists → mechanism →
scan/rule → fail condition → implementation source → deploy/rollback behaviour
```

Each such page answers three questions explicitly:

1. **What error is it stopping from reaching the next stage?**
2. **How does it mechanically decide the error occurred?** — the rule, the matching method, the threshold, the exit code.
3. **Why is this check at this layer instead of human review?**

Also record, when present: stage order and `needs` dependencies; which jobs are conditional on branch, MR, path, or environment; artifact and cache flow; hard block versus warning; allowlist / exception governance; deployment slot, promotion, and manual gates; how rollback picks its target; and known gaps. Gaps are knowledge — record what is *not* guarded.

## Evidence and drift

Every page carries provenance in `Source Ref` — repo, commit SHA, branch, observation date. Get it from `scripts/provenance.py`.

Set `最後整理` whenever the fact can drift: cloud topology, environment state, external service behaviour, anything version-dependent. Pair it with a reverify method in the body, and check `需重新整理` when that reverification has not happened yet. A drifting fact with no reverify path becomes folklore within months.

Distinguish the source system when several exist — an application repo, an observability repo, a mirror, and a production host are different worlds, and knowledge that does not say which one it describes is unusable later.

## Evidence scope — the claim must not exceed the source

A source proves exactly what it proves, and the page's wording must stay inside that boundary:

- A plan, itinerary, or design document proves **intent**, not execution or adoption.
- A draft or an upload/review email proves a **version existed**, not that it is the final content.
- A document found in a repo proves it was **written**, not that the system implements it — implementation claims need code, config, or a run.
- A historical measurement or price is a **dated fact**, not a current one — date it or drop it.
- An old worktree or branch describes **that snapshot**, not current production.

When the honest claim is weaker than the interesting claim, write the honest one and put the gap in **Open Questions**. This is the same discipline as the Confirmed / Inferred split, applied at the sentence level.

This local skill may use `Source Ref` immediately but must not fabricate the `Evidence` relation or a `Projects` match — see [notion-write.md](notion-write.md). An evidence-sensitive page stays `狀態 = Draft` with `需重新整理 = true` until Scheduled GPT resolves it; that is expected, not a defect in this skill's output.

## Relationship notes

Only `Related` and `Supersedes` exist as database columns. Everything else goes in the body as a typed candidate:

`USES` · `DEPENDS_ON` · `IMPLEMENTS` · `GUARDED_BY` · `CAUSED_BY` · `CONFIGURES` · `CONTRASTS_WITH`

### Edge semantics — every note must survive being read aloud

Before writing a typed note, read it as a literal `subject EDGE object` sentence and check it is **true and consistent with the page body**. The edges mean exactly this, nothing looser:

- `USES` — subject invokes or consumes object as part of its own mechanism.
- `DEPENDS_ON` — subject breaks or degrades without object.
- `IMPLEMENTS` — subject is an implementation **of a spec, protocol, interface, or contract**. A product, a project, or a vague "is related to" never sits on the right side of `IMPLEMENTS`.
- `GUARDED_BY` — object mechanically blocks a failure mode of subject.
- `CAUSED_BY` — subject (an incident or finding) resulted from object.
- `CONFIGURES` — subject sets or constrains object's behaviour.
- `CONTRASTS_WITH` — subject is commonly confused with object, and the page states the difference.

Two hard rules:

1. **No precise edge → plain prose.** "A 跟 B 有關" written as `A USES B` is a fabricated fact that a later reader will trust. If none of the seven edges fits exactly, say it in a normal sentence and stop.
2. **No contradiction with the body.** An edge that the body's own text undercuts (body says "we rejected X", note says `USES X`) is worse than no note — delete or fix one of them before writing.

Promote to `Related` only when the link is stable and worth navigating. Use `Supersedes` only when the new page genuinely replaces an older conclusion — then set the old page's `狀態` to `Deprecated`.
