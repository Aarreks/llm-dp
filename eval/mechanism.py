"""Why do scores change? Recall change by what scrambling does to each secret, on both benchmarks.

    python eval/mechanism.py results/mechanism CredData=/private/CredData,/private "Issue reports"=/private/issues,/private/issues

Each true row is grouped by two properties of its REAL value: guessable (under 10^8 guesses, zxcvbn) and repeated
(another copy in the window around it). The claim under test: scrambling matters only through these two, so a value
that is neither should be found equally often either way. Arguments are name=label folder,folder with windows.pkl
and reports/.
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from zxcvbn import zxcvbn

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.tools import flags, labels  # noqa: E402

TOOLS = {"credsweeper": "CredSweeper (rules + ML)", "detect-secrets": "detect-secrets", "betterleaks": "Betterleaks", "gitleaks": "Gitleaks"}
NEURAL = {"cbx": "cbx-secrets-detector", "opf": "OpenAI Privacy Filter"}
GROUPS = [("neither", False, False), ("repeated only", False, True), ("guessable only", True, False), ("both", True, True)]


def guessable(value):
    guesses = lambda v: zxcvbn(v)["guesses_log10"]
    return guesses(value[:20]) < 8 and (len(value) <= 20 or guesses(value[:64]) < 8)   # a hard prefix settles it quickly


def outcomes(root, folder):
    """Per true row: group, repository, and whether each detector found it as published and with its real value."""
    d = pd.read_pickle(os.path.join(folder, "windows.pkl"))
    d["id"] = d.id.astype(str)
    out = d[["id", "repo", "true"]].copy()
    easy = {v: guessable(v) for v in {r[1] for r, t in zip(d.original, d.true) if t}}
    out["guessable"] = [easy.get(r[1], False) for r in d.original]
    out["repeated"] = [r[1] in r[0] or r[1] in r[2] for r in d.original]
    rows = labels(root)
    rows["id"] = rows.id.astype(str)
    rows = rows[rows.id.isin(d.id)].reset_index(drop=True)
    by_id = d.set_index("id")
    for tool, name in TOOLS.items():
        for t in ("published", "original"):
            path = os.path.join(folder, "reports", f"{tool}__{t}.findings.json")
            if os.path.exists(path):
                vals = [r[1] for r in by_id[t].reindex(rows.id)]
                f = flags(rows, json.load(open(path, encoding="utf-8"))["findings"], vals)[1]
                out[f"{name}|{t}"] = out.id.map(dict(zip(rows.id, f.astype(float))))
    for kind, name in NEURAL.items():
        path = os.path.join(folder, f"windows.pkl.{kind}.npz")
        if os.path.exists(path):
            z = np.load(path)
            for t in ("published", "original"):
                out[f"{name}|{t}"] = out.id.map(dict(zip(z["id"], z[t].astype(float))))
    return out[out.true]


def main(dest, *specs):
    res = []
    for spec in specs:
        data, paths = spec.split("=", 1)
        d = outcomes(*paths.split(","))
        for name in [*TOOLS.values(), *NEURAL.values()]:
            if f"{name}|published" not in d:
                continue
            for group, g, r in GROUPS:
                x = d[(d.guessable == g) & (d.repeated == r)].dropna(subset=[f"{name}|published"])
                if len(x) < 30:
                    continue
                gap = pd.DataFrame({"repo": x.repo, "d": x[f"{name}|original"] - x[f"{name}|published"]}).groupby("repo").d.agg(["sum", "size"])
                k = np.random.default_rng(0).integers(0, len(gap), (1000, len(gap)))
                lo, hi = np.quantile(gap["sum"].to_numpy()[k].sum(1) / gap["size"].to_numpy()[k].sum(1), [0.025, 0.975])
                res.append({"benchmark": data, "detector": name, "real value is": group, "n": len(x), "repos": len(gap),
                            "scrambled": x[f"{name}|published"].mean(), "real": x[f"{name}|original"].mean(),
                            "change": (x[f"{name}|original"] - x[f"{name}|published"]).mean(), "95% low": lo, "95% high": hi})
    r = pd.DataFrame(res)
    os.makedirs(dest, exist_ok=True)
    r.to_csv(os.path.join(dest, "mechanism.csv"), index=False)
    r["cell"] = [f"{c:+.0%} [{a:+.0%}, {b:+.0%}]" for c, a, b in zip(r.change, r["95% low"], r["95% high"])]
    md = ["# Change in recall when secrets get their real values back, by kind of secret\n\nIntervals resample repositories. "
          "Guessable: under 10^8 guesses (zxcvbn). Repeated: another copy in the 1,300 characters around it. The neural models ran on "
          "samples, so their n is smaller; cells with under 30 rows are left out."]
    for data, x in r.groupby("benchmark", sort=False):
        n = x.groupby("real value is", sort=False).n.max()
        t = x.pivot(index="detector", columns="real value is", values="cell")
        t = t[[g for g, _, _ in GROUPS if g in t]].rename(columns=lambda c: f"{c} (n = {n[c]})")
        md.append(f"## {data}\n\n{t.loc[[d for d in [*NEURAL.values(), *TOOLS.values()] if d in t.index]].fillna("too few").to_markdown()}")
    open(os.path.join(dest, "mechanism.md"), "w", encoding="utf-8").write("\n\n".join(md) + "\n")
    print("\n\n".join(md))


if __name__ == "__main__":
    main(*sys.argv[1:])
