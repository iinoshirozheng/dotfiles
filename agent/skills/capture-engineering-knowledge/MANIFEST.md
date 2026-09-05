# capture-engineering-knowledge v0.4 — source manifest

**Status: installed on this machine — `~/.claude/skills/capture-engineering-knowledge/`.**

v0.4（2026-09-03）is the **Agent Knowledge OS write-contract adapter**, applied as a targeted patch over v0.3.1 per the `v0.4 OS Adapter` callout on the Notion source page 「Skill 原稿｜capture-engineering-knowledge（全域安裝）」. The canonical write destination moved from the legacy `Knowledge` database (`collection://a9417f21-96a4-408f-a701-d4cc4f43c321`) to `Knowledge Nodes` (`collection://90d45015-eaa0-4ad3-a5e4-257c2c5f1ecf`), with a new property schema (Chinese field names, `狀態` always `Draft` on local writes, `類型` mapped from the old Path A/B shapes, `Projects` as a Project-Portfolio relation instead of a multi-select, `來源 Agent` set from the actual runtime instead of hard-coded, `Agent Managed` / `輸入來源 = Local Agent` added). Patched: `SKILL.md`, `references/notion-write.md`, `references/capture-rules.md`, `references/concept-rules.md`, `references/examples.md`, `evals/cases.md`. **Unchanged, verified byte-identical to v0.3.1**: `evals/evals.json`, `scripts/alias_check.py`, `scripts/provenance.py`, `tests/mirror_check.mjs`, `tests/test_alias_check.py`, `tests/vectors.json` — the identity/lint/provenance logic is schema-agnostic, so the OS adapter does not touch it. `python tests/test_alias_check.py` and `node tests/mirror_check.mjs` both pass 19/19 after the patch.

| Field | Value |
|-------|-------|
| Version | v0.4 (OS Adapter patch over v0.3.1) |
| Authored | 2026-09-03, by Claude Code, this machine |
| Baseline | v0.3.1, taken verbatim from the Notion page 「Skill 原稿｜capture-engineering-knowledge（全域安裝）」 (13-file lineage preserved below the v0.4 callout on that page) |
| Live schema source | Fetched directly from `collection://90d45015-eaa0-4ad3-a5e4-257c2c5f1ecf` (Knowledge Nodes) and `collection://2e620960-e4d3-8144-ba5e-000be9230073` (Project Portfolio) via `notion-fetch`, not guessed from the callout prose alone |

## 逐檔 SHA-256（v0.4 安裝當下）

```
acdfd4fa7e0faf3d614cbdaf5728215efe453c73baa987941372ce098b49a56e  SKILL.md
9753c7ea5380551308151bc6e694eeb693c6244c6fddd23f36ce4c19a3aeabc0  evals/cases.md
0df1371106812da799467c057c01bcbefd35be0be73b2229a1f5ed7d4463f5f7  evals/evals.json
1546d4b9f531d970e42d36990af554d648c9f7a59f30ae6f371eed33631e90d6  references/capture-rules.md
f20a01ab51efe83f6cc1cec1c1a038ace18faafc5d55c3aab99d4180971f8fc0  references/concept-rules.md
3a297093a76c3e989f09728d03589a45897aac1aa7c6f25244c2d1d8093fae62  references/examples.md
c14df6c303681dc0f23e484443cb0521c0de982edabc3acfdf66a64b602f96c9  references/notion-write.md
089e587cada3ad7d87115cdce0e1f132daee5a3ea4263d5172bfc26a0a499a33  scripts/alias_check.py
fb3a22847f4164abab7cddd2f9cc6a61e85f7d8f2a228c58ba1588c206bea19e  scripts/provenance.py
870e142095f84840f65c9253e7b08634e95eb712146c2f59bf366d1832bac186  tests/mirror_check.mjs
eeb1076dacfb4ea0b170b11cb7ce218632466027290cf8351e4b5ea534cb4bc0  tests/test_alias_check.py
586186b282a5228936cb63206cf56d1a8ab48bf1ff1e19a11a9fffa801b34217  tests/vectors.json
```

Recompute with `shasum -a 256 <file>` from the skill root to verify. The v0.3.1 lineage (13-file verbatim source, prior SHA-256 table) remains on the Notion source page below its v0.4 callout.
