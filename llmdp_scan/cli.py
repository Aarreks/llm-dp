"""llmdp-scan: flag likely secrets in files, or in staged changes (pre-commit)."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from .extract import extract
from .router import LLM_THRESHOLD, Router

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout


def staged_files() -> dict[str, tuple[str, set[int]]]:
    """path -> (staged content, added line numbers)."""
    out = {}
    for path in _git("diff", "--cached", "--name-only", "--diff-filter=ACM").split("\n"):
        if not path:
            continue
        added: set[int] = set()
        for m in re.finditer(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", _git("diff", "--cached", "-U0", "--", path), re.M):
            start, count = int(m.group(1)), int(m.group(2) or 1)
            added.update(range(start, start + count))
        try:
            out[path] = (_git("show", f":{path}"), added)
        except (subprocess.CalledProcessError, UnicodeDecodeError):
            pass
    return out


def tree_files(paths: list[str]) -> dict[str, tuple[str, None]]:
    out = {}
    for root in paths:
        for p in [Path(root)] if Path(root).is_file() else Path(root).rglob("*"):
            if not p.is_file() or SKIP_DIRS & set(p.parts) or p.stat().st_size > 1_000_000:
                continue
            try:
                out[str(p)] = (p.read_text(encoding="utf-8"), None)
            except (UnicodeDecodeError, OSError):
                pass
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--staged", action="store_true", help="scan only lines added in the git index")
    ap.add_argument("--threshold", type=float, default=LLM_THRESHOLD, help="flag at LLM score (cost / max cost) >= this")
    ap.add_argument("--word-filter", action="store_true",
                    help="skip word-like strings before the LLM: faster, but misses human-chosen passwords")
    ap.add_argument("--model", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    files = staged_files() if a.staged else tree_files(a.paths)
    found = [(path, c) for path, (text, added) in files.items() for c in extract(text)
             if added is None or c.line in added]
    # A value repeated in a file is cheap to predict the second time, so its first occurrence decides for all.
    first: dict[tuple[str, str], int] = {}
    for k, (path, c) in enumerate(found):
        first.setdefault((path, c.text), k)
    uniq = sorted(first.values())
    decided = dict(zip(uniq, Router(a.model, a.threshold, word_filter=a.word_filter).decide(
        [(found[k][1].prefix, found[k][1].text, found[k][1].closing) for k in uniq])))
    verdicts = [decided[first[(path, c.text)]] for path, c in found]
    findings = [{"path": path, "line": c.line, "reason": reason, "score": None if score is None else round(score, 2)}
                for (path, c), (flagged, reason, score) in zip(found, verdicts) if flagged]

    if a.json:
        print(json.dumps(findings, indent=1))
    else:
        for f in findings:
            score = f"  {f['score']}" if f["score"] is not None else ""
            print(f"{f['path']}:{f['line']}  {f['reason']}{score}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
