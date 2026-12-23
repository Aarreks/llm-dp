"""Second benchmark: secrets in GitHub issues, with real values (Ahmed et al., doi 10.5281/zenodo.19622962, CC BY 4.0).

    python eval/issues.py path/to/main_data.csv path/to/CredData /private/issues [--train path/to/train.csv]

This dataset was released unscrambled, so the experiment runs forwards: apply CredData's own scramble to it and see
whether scores rise the same way. Writes the four versions as file trees plus labels in CredData's layout, so
tools.py, strata.py, windows.py, neural.py and train.py run on it unchanged. One file per labeled string.

Labeled strings often include the key name (`password: value`). The value is cut out with one rule, applied to
secrets and non-secrets alike. All true rows are kept, plus an equal number of non-secrets from random rows.
"""
import argparse
import csv
import os
import re
import sys
import zlib
from collections import Counter, defaultdict
from types import SimpleNamespace

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obfuscate import faithful  # noqa: E402

TREES = ["published", "consistent", "faithful", "original"]
URI = re.compile(r"://[^\s:/@]*:([^\s@/]{3,})@")
ASSIGNED = re.compile(r"""(?:[=:]|=>)\s*(?:Bearer\s+|Basic\s+)?["'`]?([^\s"'`=:][^\s"'`]{3,299}?)["'`;,)\]}]*\s*$""", re.I)
PASSWORD = re.compile(r"pass|pwd", re.I)


def value_of(s):
    if m := URI.search(s):
        return m.group(1)
    if m := ASSIGNED.search(s):
        return m.group(1)
    s = s.strip().strip("\"'`,;()[]{}")
    return s if 4 <= len(s) <= 300 and not re.search(r"\s", s) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("main_csv")
    ap.add_argument("creddata")
    ap.add_argument("out")
    ap.add_argument("--train", nargs="*", default=[], help="splits some detectors were trained on; rows get repo prefix `seen-`")
    a = ap.parse_args()
    here = os.getcwd()
    os.chdir(a.creddata)   # CredData's modules read their configuration from the working directory
    sys.path.insert(0, a.creddata)
    import random

    import obfuscate_creds as cd
    os.chdir(here)
    gen, cd.logger.disabled = cd.gen_random_value, True

    def scramble(value, seed):
        """CredData's scramble; its plain random generator where its JWT code rejects a malformed token."""
        random.seed(seed)
        tries = iter(range(2000))   # its retry loop never ends on values with fixed characters such as `____`
        cd.gen_random_value = lambda v: gen(v) if next(tries, None) is not None else 1 / 0
        try:
            return cd.get_obfuscated_value(value, SimpleNamespace(PredefinedPattern="", Category=""))
        except ZeroDivisionError:
            return None
        except ValueError:
            return gen(value)
    csv.field_size_limit(10**9)
    d = pd.read_csv(a.main_csv, keep_default_na=False, low_memory=False)
    d["true"] = d.label.astype(int) == 1
    d["value"] = d.candidate_string.map(value_of)
    seen = {c for t in a.train for c in pd.read_csv(t, usecols=["candidate_string"], keep_default_na=False).candidate_string}
    stats = Counter(rows=len(d), true=int(d.true.sum()))
    ok = pd.Series([isinstance(v, str) and v in c and c in b for v, c, b in zip(d.value, d.candidate_string, d.body)], index=d.index)
    stats["true rows with a usable value"] = int((ok & d.true).sum())
    stats["non-secret rows with a usable value"] = int((ok & ~d.true).sum())
    d = d[ok].drop_duplicates(["url", "value"])
    d = pd.concat([d[d.true], d[~d.true].sample(min(int(d.true.sum()), int((~d.true).sum())), random_state=0)])
    repos_with = d[d.true].groupby("value").repository_url.nunique()
    meta = defaultdict(list)
    for i, r in zip(d.index, d.itertuples()):
        body = r.body.replace("\r\n", "\n").replace("\r", "\n")
        cand = r.candidate_string.replace("\r\n", "\n").replace("\r", "\n")
        at = body.find(cand)
        at = at + cand.rfind(r.value) if at >= 0 else -1
        if at < 0:
            stats["dropped (line endings)"] += 1
            continue
        parts = body[:at].split(r.value), body[at + len(r.value):].split(r.value)
        copies = len(parts[0]) + len(parts[1]) - 1
        rng = [scramble(r.value, zlib.crc32(f"{i}|{k}".encode())) if r.true else r.value for k in range(copies)]
        if any(v is None or len(v) != len(r.value) for v in rng):
            stats["dropped (CredData's scramble fails or changes the length)"] += 1
            continue
        new = {"original": [r.value] * copies, "published": rng, "consistent": [rng[len(parts[0]) - 1]] * copies,
               "faithful": [faithful(r.value, rng[len(parts[0]) - 1], int(repos_with.get(r.value, 1)))] * copies}
        repo = ("seen-" if r.candidate_string in seen else "") + f"{zlib.crc32(r.repository_url.encode()):08x}"
        row, col = body[:at].count("\n") + 1, at - (body.rfind("\n", 0, at) + 1)
        for t in TREES:
            vals = new[t] if r.true else new["original"]
            pieces = parts[0] + parts[1]
            text = pieces[0]
            for v, p in zip(vals, pieces[1:]):
                text += v + p
            path = os.path.join(a.out, "trees", t, repo, "_", f"{i}.md")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)
        kind = "Password" if URI.search(cand) or PASSWORD.search(cand[:cand.rfind(r.value)]) or "Password" in r.secret_type else "Key"
        stats[f"kept: {kind}, {'true' if r.true else 'non-secret'}"] += 1
        stats["true rows whose value appears again in the issue"] += bool(r.true and copies > 1)
        meta[repo].append([i, i, "GitHub", repo, f"data/{repo}/_/{i}.md", row, row, "T" if r.true else "F", col, col + len(r.value), "", "", kind])
    os.makedirs(os.path.join(a.out, "meta"), exist_ok=True)
    for repo, rows in meta.items():
        with open(os.path.join(a.out, "meta", f"{repo}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow("Id,FileID,Domain,RepoName,FilePath,LineStart,LineEnd,GroundTruth,ValueStart,ValueEnd,CryptographyKey,PredefinedPattern,Category".split(","))
            w.writerows(rows)
    for k, v in stats.items():
        print(f"{v:7d}  {k}")


if __name__ == "__main__":
    main()
