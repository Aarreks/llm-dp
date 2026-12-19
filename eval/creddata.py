"""Convert Samsung CredData into the eval CSV format (id, repo, category, label, candidate, prefix, closing).

    git clone https://github.com/Samsung/CredData && cd CredData
    pip install -r requirements.txt && python download_data.py --data_dir data --jobs 8
    python eval/creddata.py path/to/CredData data/creddata.csv

Uses single-line rows with a labeled value span (ValueStart/ValueEnd). T -> 1; F and X (template) -> 0.
Exact duplicates (same value, same line text before it) are dropped.

CAVEAT: CredData replaces every True value with random characters of the same class and length
(obfuscate_creds.py) and leaves False/Template values as they were. Positives are therefore random by
construction, which flatters every randomness scorer, ours and token efficiency alike. The negatives are real.
"""
import csv
import glob
import os
import sys
from collections import Counter

CONTEXT_LINES = 20
QUOTES = "\"'`"


def main(root, out):
    drop, seen, kept = Counter(), set(), 0
    files: dict[str, list[str]] = {}
    with open(out, "w", newline="", encoding="utf-8") as fout:
        w = csv.DictWriter(fout, fieldnames=["id", "repo", "category", "label", "candidate", "prefix", "closing"])
        w.writeheader()
        for meta in sorted(glob.glob(os.path.join(root, "meta", "*.csv"))):
            for r in csv.DictReader(open(meta, encoding="utf-8")):
                if not r["ValueStart"] or not r["ValueEnd"]:
                    drop["no value span"] += 1
                    continue
                if r["LineStart"] != r["LineEnd"]:
                    drop["multi-line"] += 1
                    continue
                path = os.path.join(root, r["FilePath"])
                if path not in files:
                    try:
                        text = open(path, encoding="utf-8", errors="replace").read()
                        files[path] = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
                    except OSError:
                        files[path] = None
                lines = files[path]
                i, a, b = int(r["LineStart"]) - 1, int(r["ValueStart"]), int(r["ValueEnd"])
                if lines is None or i >= len(lines) or b > len(lines[i]) or a >= b:
                    drop["file or span missing"] += 1
                    continue
                line = lines[i]
                value, before = line[a:b], line[:a]
                if (value, before) in seen:
                    drop["duplicate"] += 1
                    continue
                seen.add((value, before))
                after = line[b:b + 1]
                w.writerow({
                    "id": r["Id"], "repo": r["RepoName"], "category": r["Category"],
                    "label": int(r["GroundTruth"] == "T"), "candidate": value,
                    "prefix": "\n".join(lines[max(0, i - CONTEXT_LINES): i] + [before]),
                    "closing": after if after in QUOTES else ("\n" if not after.strip() else ""),
                })
                kept += 1
    print(f"kept {kept}; dropped {dict(drop)}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
