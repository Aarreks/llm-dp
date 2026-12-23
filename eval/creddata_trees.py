"""Build file trees that differ from CredData's published `data/` only in how true credentials are written.

    python eval/creddata_trees.py path/to/CredData /private/trees

  original/     the files as they are in the source repos (CredData/tmp), before obfuscation
  consistent/   the published files, except that a true value which repeats in a file gets the SAME scrambled
                string each time (published CredData scrambles every occurrence independently)
  faithful/     consistent, plus structure-preserving replacement of word-like values (eval/obfuscate.py)

`original/` holds real credentials that are public on GitHub, and `faithful/` keeps the ones that are common
defaults. Keep both out of any repository, never test whether a value is live, publish aggregate numbers only.
"""
import binascii
import csv
import glob
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obfuscate import faithful  # noqa: E402

MIN_GLOBAL = 8   # unlabeled copies of a true value are also rewritten when the value is at least this long


def norm(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def original_paths(root):
    """(CredData repo id, file id) -> path of the original file in CredData/tmp."""
    out = {}
    for repo_id in json.load(open(os.path.join(root, "snapshot.json"), encoding="utf-8")):
        new_id = f"{binascii.crc32(binascii.unhexlify(repo_id)):08x}"
        base = os.path.join(root, "tmp", repo_id)
        for dirpath, dirs, names in os.walk(base):
            dirs[:] = [d for d in dirs if d != ".git"]
            for name in names:
                short = os.path.relpath(os.path.join(dirpath, name), base).replace("\\", "/")
                out[(new_id, hashlib.sha256(short.encode()).hexdigest()[:8])] = os.path.join(dirpath, name)
    return out


def true_spans(meta_rows):
    return sorted((int(r["LineStart"]) - 1, int(r["ValueStart"]), int(r["ValueEnd"])) for r in meta_rows
                  if r["GroundTruth"] == "T" and r["LineStart"] == r["LineEnd"] and r["ValueStart"] and r["ValueEnd"]
                  and 0 <= int(r["ValueStart"]) < int(r["ValueEnd"]))


def main(root, dest):
    orig = original_paths(root)
    rows = defaultdict(list)
    for m in glob.glob(os.path.join(root, "meta", "*.csv")):
        for r in csv.DictReader(open(m, encoding="utf-8")):
            rows[r["FilePath"]].append(r)
    variants = ("original", "consistent", "faithful")
    files, repos_with = [], defaultdict(set)
    stats = Counter()
    for dirpath, _, names in os.walk(os.path.join(root, "data")):
        for name in names:
            src = os.path.join(dirpath, name)
            rel = os.path.relpath(src, os.path.join(root, "data")).replace("\\", "/")
            repo, file_id = rel.split("/")[0], os.path.splitext(name)[0]
            try:
                raw = open(src, "rb").read()
            except OSError:   # antivirus can block a file from a security-tool repository after it was written
                stats["skipped (blocked by the system)"] += 1
                continue
            targets = {v: os.path.join(dest, v, rel) for v in variants}
            for t in targets.values():
                os.makedirs(os.path.dirname(t), exist_ok=True)
            try:
                pub = norm(raw.decode()).split("\n")
                o = norm(open(orig[(repo, file_id)], "rb").read().decode()).split("\n")
                assert len(o) == len(pub)
            except (KeyError, UnicodeDecodeError, OSError, AssertionError):
                stats["copied as published (license files, not text, or no original)"] += 1
                for t in targets.values():
                    open(t, "wb").write(raw)
                continue
            spans = [(i, a, b) for i, a, b in true_spans(rows.get("data/" + rel, []))
                     if i < len(o) and b <= len(o[i]) and len(o[i]) == len(pub[i])]
            for i, a, b in spans:
                repos_with[o[i][a:b]].add(repo)
            files.append((targets, pub, o, spans))
    for targets, pub, o, spans in files:
        stats["files"] += 1
        open(targets["original"], "w", encoding="utf-8", newline="").write("\n".join(o))
        # the first labeled occurrence of each original value fixes its replacement for the whole file
        mapping, order = {}, []
        for i, a, b in spans:
            value, scrambled = o[i][a:b], pub[i][a:b]
            stats["true spans"] += 1
            if value == scrambled:
                stats["true spans not scrambled by CredData"] += 1
            elif value in mapping:
                stats["true spans that repeat an earlier true value in the file"] += 1
            else:
                mapping[value] = scrambled
            order.append((i, a, b, value))
        stats["distinct true values (per file)"] += len(mapping)
        for variant in ("consistent", "faithful"):
            new = dict(mapping)
            if variant == "faithful":
                new = {v: faithful(v, s, len(repos_with[v])) for v, s in mapping.items()}
                stats["faithful: kept as is (easy or shared default)"] += sum(v == n for v, n in new.items())
                stats["faithful: words swapped"] += sum(v != n and n != mapping[v] for v, n in new.items())
                stats["faithful: same as CredData's scramble"] += sum(n == mapping[v] for v, n in new.items())
            lines = list(pub)
            for i, a, b, value in order:
                if value in new:
                    lines[i] = lines[i][:a] + new[value] + lines[i][b:]
            text = "\n".join(lines)
            for value, replacement in new.items():
                if len(value) >= MIN_GLOBAL and value != replacement and value in text:
                    stats[f"{variant}: values also rewritten outside labeled spans"] += 1
                    text = text.replace(value, replacement)
            open(targets[variant], "w", encoding="utf-8", newline="").write(text)
    for k, v in sorted(stats.items()):
        print(f"{v:7d}  {k}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
