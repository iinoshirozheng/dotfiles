#!/usr/bin/env node
/**
 * Algorithm-verification mirror of scripts/alias_check.py.
 *
 * Purpose: machines without a Python interpreter (e.g. the machine this tree
 * was authored on) can still verify the identity/lint ALGORITHM against the
 * shared vectors in tests/vectors.json. The canonical implementation remains
 * alias_check.py — run tests/test_alias_check.py on any machine that has
 * Python before installing the skill. If the two implementations ever
 * disagree, the Python file + vectors are the source of truth and this
 * mirror is the thing to fix.
 *
 * Run:  node tests/mirror_check.mjs
 */

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const VECTORS = JSON.parse(readFileSync(join(here, "vectors.json"), "utf-8"));

const INVENTORY_ID = /^[PKT]\d{3}$/i;

const normalize = (s) => s.trim().replace(/\s+/g, " ").toLowerCase();

const splitAliases = (raw) =>
  raw ? raw.split(/[;,]/).map((p) => p.trim()).filter(Boolean) : [];

function identity(term, name, aliasesRaw = "") {
  const q = normalize(term);
  if (!q) return "CREATE";
  if (q === normalize(name)) return "UPDATE";
  for (const alias of splitAliases(aliasesRaw)) {
    if (q === normalize(alias)) return "UPDATE";
  }
  return "CREATE";
}

function lint(aliasesRaw) {
  const violations = [];
  if (!aliasesRaw || !aliasesRaw.trim()) return violations;
  if (aliasesRaw.includes(",")) {
    violations.push("separator: ',' found — write aliases joined with '; '");
  }
  const seen = new Map();
  for (const alias of splitAliases(aliasesRaw)) {
    if (INVENTORY_ID.test(alias)) {
      violations.push(`inventory-id: ${alias} names a ledger row, not the concept`);
    }
    const key = normalize(alias);
    if (seen.has(key)) {
      violations.push(`duplicate: ${alias} repeats ${seen.get(key)} after normalization`);
    } else {
      seen.set(key, alias);
    }
  }
  return violations;
}

const kindOf = (v) => v.split(":", 1)[0];

let failures = [];

for (const v of VECTORS.identity) {
  const got = identity(v.term, v.name, v.aliases ?? "");
  if (got !== v.expected) {
    failures.push(`identity ${v.id}: expected ${v.expected}, got ${got}`);
  }
}

for (const v of VECTORS.lint) {
  const violations = lint(v.aliases);
  if (violations.length !== v.expect_violations) {
    failures.push(
      `lint ${v.id}: expected ${v.expect_violations} violations, got ${violations.length}: ${JSON.stringify(violations)}`
    );
    continue;
  }
  const gotKinds = [...new Set(violations.map(kindOf))].sort();
  const wantKinds = [...new Set(v.expect_kinds)].sort();
  if (JSON.stringify(gotKinds) !== JSON.stringify(wantKinds)) {
    failures.push(`lint ${v.id}: expected kinds ${wantKinds}, got ${gotKinds}`);
  }
}

const total = VECTORS.identity.length + VECTORS.lint.length;
if (failures.length) {
  for (const f of failures) console.log(`FAIL  ${f}`);
  console.log(`\n${failures.length}/${total} vectors FAILED`);
  process.exit(1);
}
console.log(`OK  ${total}/${total} vectors passed (Node mirror)`);
