#!/usr/bin/env python3
"""Regression tests for scripts/alias_check.py — stdlib only, no pytest needed.

Run from the skill root (the directory containing scripts/ and tests/):

    python tests/test_alias_check.py

Exit 0 = all vectors pass. Exit 1 = at least one failure (each printed).
Vectors live in tests/vectors.json and are shared with tests/mirror_check.mjs.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from alias_check import identity, lint  # noqa: E402

VECTORS = json.loads(
    (Path(__file__).resolve().parent / "vectors.json").read_text(encoding="utf-8")
)


def kind_of(violation: str) -> str:
    return violation.split(":", 1)[0]


def main() -> int:
    failures: list[str] = []

    for v in VECTORS["identity"]:
        got = identity(v["term"], v["name"], v.get("aliases", ""))
        if got != v["expected"]:
            failures.append(
                f"identity {v['id']}: expected {v['expected']}, got {got} "
                f"(term={v['term']!r}, name={v['name']!r}, aliases={v.get('aliases', '')!r})"
            )

    for v in VECTORS["lint"]:
        violations = lint(v["aliases"])
        if len(violations) != v["expect_violations"]:
            failures.append(
                f"lint {v['id']}: expected {v['expect_violations']} violations, "
                f"got {len(violations)}: {violations}"
            )
            continue
        got_kinds = sorted({kind_of(x) for x in violations})
        want_kinds = sorted(set(v["expect_kinds"]))
        if got_kinds != want_kinds:
            failures.append(
                f"lint {v['id']}: expected kinds {want_kinds}, got {got_kinds}"
            )

    total = len(VECTORS["identity"]) + len(VECTORS["lint"])
    if failures:
        for f in failures:
            print(f"FAIL  {f}")
        print(f"\n{len(failures)}/{total} vectors FAILED")
        return 1
    print(f"OK  {total}/{total} vectors passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
