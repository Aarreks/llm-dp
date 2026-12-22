"""Convert Samsung CredData into the eval CSV format (id, repo, category, label, candidate, prefix, closing).

    git clone https://github.com/Samsung/CredData && cd CredData
    pip install -r requirements.txt && python download_data.py --data_dir data --jobs 8
    python eval/creddata.py path/to/CredData data/creddata.csv
    python eval/creddata.py path/to/CredData /private/original.csv --tree /private/trees/original --ids-from data/creddata.csv [--first]

Uses single-line rows with a labeled value span (ValueStart/ValueEnd). T -> 1; F and X (template) -> 0.
Exact duplicates (same value, same line text before it) are dropped.

--tree reads the files from another tree built by creddata_trees.py (same lines and columns, different
credential text). --ids-from keeps exactly the rows of an earlier output. --first takes each row's context at
the value's FIRST occurrence in its file, which is what the scanner scores.

CredData as published replaces every True value with random characters of the same class and length and
leaves False/Template values as they were. See the README for what that does to scores.
"""
import argparse
import csv
import glob
import os
from collections import Counter

CONTEXT_LINES = 20
QUOTES = "\"'`"
FIELDS = ["id", "repo", "category", "label", "candidate", "prefix", "closing"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("out")
    ap.add_argument("--tree")
    ap.add_argument("--ids-from")
    ap.add_argument("--first", action="store_true")
    a = ap.parse_args()
    csv.field_size_limit(10**9)
    keep = None
    if a.ids_from:
        keep = {r["id"]: r for r in csv.DictReader(open(a.ids_from, newline="", encoding="utf-8"))}
    tree = a.tree or os.path.join(a.root, "data")
    drop, seen, kept, files = Counter(), set(), 0, {}
    with open(a.out, "w", newline="", encoding="utf-8") as fout:
        w = csv.DictWriter(fout, fieldnames=FIELDS)
        w.writeheader()
        for meta in sorted(glob.glob(os.path.join(a.root, "meta", "*.csv"))):
            for r in csv.DictReader(open(meta, encoding="utf-8")):
                if keep is not None and r["Id"] not in keep:
                    continue
                if not r["ValueStart"] or not r["ValueEnd"]:
                    drop["no value span"] += 1
                    continue
                if r["LineStart"] != r["LineEnd"]:
                    drop["multi-line"] += 1
                    continue
                path = os.path.join(tree, r["FilePath"].split("/", 1)[1])
                if path not in files:
                    try:
                        text = open(path, encoding="utf-8", errors="replace").read()
                        files[path] = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
                    except OSError:
                        files[path] = None
                lines = files[path]
                i, s, e = int(r["LineStart"]) - 1, int(r["ValueStart"]), int(r["ValueEnd"])
                if lines is None or i >= len(lines) or e > len(lines[i]) or s >= e:
                    drop["file or span missing"] += 1
                    continue
                line = lines[i]
                value = line[s:e]
                label = int(r["GroundTruth"] == "T")
                if keep is None:
                    if (value, line[:s]) in seen:
                        drop["duplicate"] += 1
                        continue
                    seen.add((value, line[:s]))
                elif not label and value != keep[r["Id"]]["candidate"]:
                    drop["non-secret differs between trees"] += 1
                    continue
                if a.first:
                    for j in range(i):   # earliest line containing the value
                        k = lines[j].find(value)
                        if k >= 0:
                            i, s, e, line = j, k, k + len(value), lines[j]
                            break
                after = line[e:e + 1]
                w.writerow({
                    "id": r["Id"], "repo": r["RepoName"], "category": r["Category"], "label": label, "candidate": value,
                    "prefix": "\n".join(lines[max(0, i - CONTEXT_LINES): i] + [line[:s]]),
                    "closing": after if after in QUOTES else ("\n" if not after.strip() else ""),
                })
                kept += 1
    print(f"kept {kept}; dropped {dict(drop)}")


if __name__ == "__main__":
    main()
