"""llmdp-scan: flag likely secrets in files, or in staged changes (pre-commit)."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from .extract import extract, mixed
from .stage0 import stage0

# Provisional, set from the synthetic smoke set (results/synthetic). Re-set from SecretBench.
THRESHOLD = 1.2  # 100% recall, 30% FPR on the smoke set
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
    ap.add_argument("--threshold", type=float, default=THRESHOLD, help="flag at DP cost per char >= this")
    ap.add_argument("--model", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    files = staged_files() if a.staged else tree_files(a.paths)
    findings, scorer = [], None
    for path, (text, added) in files.items():
        for c in extract(text):
            if added is not None and c.line not in added:
                continue
            verdict = stage0(c.text)
            if (verdict and verdict[0] == "skip") or (not verdict and not mixed(c.text)):
                continue
            if verdict:
                findings.append({"path": path, "line": c.line, "reason": verdict[1], "score": None})
                continue
            if scorer is None:
                from .dp import DEFAULT_MODEL, Scorer
                scorer = Scorer(a.model or DEFAULT_MODEL)
            per_char = scorer.cost(c.prefix, c.text + c.closing, closed=True).log10 / len(c.text)
            if per_char >= a.threshold:
                findings.append({"path": path, "line": c.line, "reason": "llm_dp", "score": round(per_char, 2)})

    if a.json:
        print(json.dumps(findings, indent=1))
    else:
        for f in findings:
            score = f"  {f['score']}/char" if f["score"] is not None else ""
            print(f"{f['path']}:{f['line']}  {f['reason']}{score}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
