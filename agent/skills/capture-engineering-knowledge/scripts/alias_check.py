#!/usr/bin/env python3
"""Deterministic identity verdict and alias hygiene for capture-engineering-knowledge.

This script executes the *mechanical* half of the dedup and alias rules —
Stage 2 identity (references/notion-write.md) and the mechanical alias
hygiene checks (references/concept-rules.md). The semantic half (title
replacement test, question replacement test) is judgement and stays with
the model; this script never claims to decide it.

Usage:
    python alias_check.py identity "<term>" --name "<Name>" [--aliases "<Aliases>"]
        Prints UPDATE (same item) or CREATE (not a duplicate). Exit 0 either way.

    python alias_check.py lint --aliases "<Aliases>"
        Prints one line per violation. Exit 0 when clean, exit 1 when any
        violation was found.

Identity rules (mirrors notion-write.md Stage 2):
    normalize(s) = lowercase -> trim -> collapse internal whitespace to one space.
    The term is the same item iff it equals normalize(Name) or exactly equals
    one individual alias after normalization. Substring overlap is never
    identity. Aliases split on ';' and — read-side legacy tolerance — on ','.

Lint rules (mechanical subset of concept-rules.md):
    - inventory-id shaped alias (P018 / K001 / T003 style) is forbidden;
    - a comma in the raw alias string means a legacy/wrong separator
      (writes must join with '; ');
    - duplicate aliases after normalization are redundant.
"""

import argparse
import re
import sys

# Inventory/ledger id shapes observed in the Knowledge database
# (P/K/T + digits, e.g. P018, K001, T003). Case-insensitive.
INVENTORY_ID = re.compile(r"^[PKT]\d{3}$", re.IGNORECASE)


def normalize(s: str) -> str:
    """lowercase -> trim -> collapse internal whitespace runs to one space."""
    return re.sub(r"\s+", " ", s.strip()).lower()


def split_aliases(raw: str) -> list[str]:
    """Split an Aliases string into individual aliases.

    Writes always use ';'. Reads also split on ',' because legacy bulk-migration
    rows used comma separators; real alias names never contain commas, so this
    widens recall without false identity.
    """
    if not raw:
        return []
    parts = re.split(r"[;,]", raw)
    return [p.strip() for p in parts if p.strip()]


def identity(term: str, name: str, aliases_raw: str = "") -> str:
    """Return 'UPDATE' when term is the same item as the page, else 'CREATE'."""
    q = normalize(term)
    if not q:
        return "CREATE"
    if q == normalize(name):
        return "UPDATE"
    for alias in split_aliases(aliases_raw):
        if q == normalize(alias):
            return "UPDATE"
    return "CREATE"


def lint(aliases_raw: str) -> list[str]:
    """Return a list of human-readable violations for an Aliases string."""
    violations: list[str] = []
    if not aliases_raw or not aliases_raw.strip():
        return violations  # empty is explicitly allowed (and often safest)

    if "," in aliases_raw:
        violations.append(
            "separator: ',' found — write aliases joined with '; ' "
            "(comma-separated strings break exact-match dedup)"
        )

    aliases = split_aliases(aliases_raw)
    seen: dict[str, str] = {}
    for alias in aliases:
        if INVENTORY_ID.match(alias):
            violations.append(
                f"inventory-id: {alias!r} names a ledger row, not the concept — "
                "keep it in Source Ref / provenance, never in Aliases"
            )
        key = normalize(alias)
        if key in seen:
            violations.append(f"duplicate: {alias!r} repeats {seen[key]!r} after normalization")
        else:
            seen[key] = alias
    return violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p_id = sub.add_parser("identity", help="decide UPDATE vs CREATE for a term")
    p_id.add_argument("term")
    p_id.add_argument("--name", required=True)
    p_id.add_argument("--aliases", default="")

    p_lint = sub.add_parser("lint", help="check an Aliases string for mechanical violations")
    p_lint.add_argument("--aliases", required=True)

    args = parser.parse_args(argv)

    if args.command == "identity":
        print(identity(args.term, args.name, args.aliases))
        return 0

    violations = lint(args.aliases)
    for v in violations:
        print(v)
    if not violations:
        print("OK")
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
