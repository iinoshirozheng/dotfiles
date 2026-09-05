#!/usr/bin/env python3
"""Print the Source Ref string for a Knowledge page.

Usage:
    python provenance.py [repo_path]

Output (single line), e.g.:
    SinoCloudChat @ commit f0889a19 (branch main), observed 2026-08-12

Falls back gracefully when the path is not a git repository, so the caller
always gets a usable string instead of a traceback.
"""

import subprocess
import sys
from datetime import date
from pathlib import Path


def _git(repo: Path, *args: str) -> str | None:
    try:
        out = subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return out.stdout.strip() or None


def source_ref(repo_path: str | None = None) -> str:
    repo = Path(repo_path or ".").resolve()
    today = date.today().isoformat()

    root = _git(repo, "rev-parse", "--show-toplevel")
    if root is None:
        return f"{repo.name} (not a git repository), observed {today}"

    name = Path(root).name
    sha = _git(repo, "rev-parse", "--short=8", "HEAD") or "unknown"
    branch = _git(repo, "rev-parse", "--abbrev-ref", "HEAD") or "unknown"
    dirty = _git(repo, "status", "--porcelain")

    ref = f"{name} @ commit {sha} (branch {branch})"
    if dirty:
        ref += " [uncommitted changes present]"
    return f"{ref}, observed {today}"


if __name__ == "__main__":
    print(source_ref(sys.argv[1] if len(sys.argv) > 1 else None))
