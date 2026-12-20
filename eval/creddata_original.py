"""Rebuild CredData candidates with their ORIGINAL, unscrambled values.

CredData's download script checks out each source repo at a pinned commit (CredData/tmp/<repo>) and then
scrambles the labeled values in its own copy (CredData/data). The originals are still in tmp/, at the same
line and column. This writes the same rows as eval/creddata.py but sliced from the original files.

The output holds real credentials that are public on GitHub. Keep it out of any repository, never test
whether a value is live, and publish aggregate numbers only.

    python eval/creddata_original.py path/to/CredData data/creddata.csv /somewhere/private/creddata_original.csv [first]

With `first`, each row's context is taken at the value's FIRST occurrence in its file. That is what the
scanner scores: a value repeated further down is predictable from above, so its first occurrence decides.
"""
import binascii
import csv
import glob
import hashlib
import json
import os
import sys
from collections import Counter

from creddata import CONTEXT_LINES, QUOTES


def main(root, published_csv, out, mode=""):
    csv.field_size_limit(10**9)
    snap = json.load(open(os.path.join(root, "snapshot.json"), encoding="utf-8"))
    files = {}   # (new repo id, file id) -> original path
    for repo_id in snap:
        new_id = f"{binascii.crc32(binascii.unhexlify(repo_id)):08x}"
        base = os.path.join(root, "tmp", repo_id)
        for dirpath, dirs, names in os.walk(base):
            dirs[:] = [d for d in dirs if d != ".git"]
            for name in names:
                short = os.path.relpath(os.path.join(dirpath, name), base).replace("\\", "/")
                files[(new_id, hashlib.sha256(short.encode()).hexdigest()[:8])] = os.path.join(dirpath, name)
    meta = {r["Id"]: r for m in glob.glob(os.path.join(root, "meta", "*.csv"))
            for r in csv.DictReader(open(m, encoding="utf-8"))}
    cache, drop, kept = {}, Counter(), 0
    with open(published_csv, newline="", encoding="utf-8") as fin, open(out, "w", newline="", encoding="utf-8") as fout:
        w = csv.DictWriter(fout, fieldnames=["id", "repo", "category", "label", "candidate", "prefix", "closing"])
        w.writeheader()
        for pub in csv.DictReader(fin):
            r = meta[pub["id"]]
            path = files.get((r["RepoName"], r["FileID"]))
            if path is None:
                drop["original file missing"] += 1
                continue
            if path not in cache:
                try:
                    text = open(path, encoding="utf-8", errors="replace").read()
                    cache[path] = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
                except OSError:
                    cache[path] = None
            lines = cache[path]
            i, a, b = int(r["LineStart"]) - 1, int(r["ValueStart"]), int(r["ValueEnd"])
            pub_line_len = len(pub["prefix"].rsplit("\n", 1)[-1]) + len(pub["candidate"])
            if lines is None or i >= len(lines) or b > len(lines[i]) or len(lines[i]) < pub_line_len:
                drop["unreadable or misaligned"] += 1
                continue
            line = lines[i]
            value = line[a:b]
            if pub["label"] == "0" and value != pub["candidate"]:
                drop["non-secret differs from published"] += 1
                continue
            if mode == "first":
                for j in range(i):   # earliest line containing the value
                    k = lines[j].find(value)
                    if k >= 0:
                        i, a, b, line = j, k, k + len(value), lines[j]
                        break
            after = line[b:b + 1]
            w.writerow({"id": pub["id"], "repo": pub["repo"], "category": pub["category"], "label": pub["label"],
                        "candidate": value, "prefix": "\n".join(lines[max(0, i - CONTEXT_LINES): i] + [line[:a]]),
                        "closing": after if after in QUOTES else ("\n" if not after.strip() else "")})
            kept += 1
    print(f"kept {kept}; dropped {dict(drop)}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
