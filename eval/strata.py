"""Is a scanner right to skip real passwords because they are trivial? Recall by how guessable the REAL password is.
Also two robustness checks on the overall drop: every repository weighted equally, and inconsistently labeled values removed.

    python eval/strata.py path/to/CredData /private/reports results/creddata_tools published=... original=/private/trees/original ...

The same rows are compared in every tree; the stratum comes from the original value (zxcvbn guesses), so a row
stays in its stratum even where the published file shows gibberish. Aggregates only: no values are written.
"""
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from zxcvbn import zxcvbn

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.tools import bootstrap, flags, labels, values  # noqa: E402

BINS = [(-1, 3, "trivial (< 10^3 guesses, e.g. `password`)"), (3, 6, "weak (10^3 to 10^6)"),
        (6, 10, "medium (10^6 to 10^10)"), (10, 999, "strong (> 10^10)")]


def main(root, reports, out, *specs):
    trees = dict(s.split("=", 1) for s in specs)
    rows = labels(root)
    pw = (rows.true & (rows.cat == "Password")).to_numpy()
    sub = rows[rows.path.isin(rows.path[pw])]
    keep = rows.index.isin(sub.index)
    with ProcessPoolExecutor(len(trees)) as pool:
        vals = dict(zip(trees, pool.map(values, [sub] * len(trees), trees.values())))
    orig = np.array(vals["original"], dtype=object)
    y = pw[keep] & np.array([v is not None for v in orig])
    g = np.array([zxcvbn(v[:64])["guesses_log10"] if ok else np.nan for v, ok in zip(orig, y)])
    noisy = {v for v, t in zip(vals["original"], sub.true) if not t and v is not None}
    clean = y & ~np.isin(orig.astype(str), list(noisy))
    res, robust = [], []
    for tool in ("credsweeper", "credsweeper_rules", "detect-secrets", "gitleaks", "betterleaks"):
        fl = {}
        for t in trees:
            d = json.load(open(os.path.join(reports, f"{tool}__{t}.findings.json"), encoding="utf-8"))
            fl[t] = flags(sub, d["findings"], vals[t])[1]
        for name, m, each in (("all rows", y, False), ("each repository weighted equally", y, True),
                              ("values never labeled non-secret in these files", clean, False)):
            rec = {t: pd.Series(fl[t][m]).groupby(sub.repo[m].to_numpy()).mean() if each else pd.Series(fl[t][m]) for t in trees}
            rng = np.random.default_rng(0)
            if each:
                gap = (rec["original"] - rec["published"]).to_numpy()
                ci = np.quantile(gap[rng.integers(0, len(gap), (1000, len(gap)))].mean(1), [0.025, 0.975])
            else:
                ci = bootstrap(sub, y, fl["published"], fl["original"], m)
            robust.append({"tool": d["tool"], "passwords": name, "n": int(m.sum()), **{t: rec[t].mean() for t in trees},
                           "original - published": rec["original"].mean() - rec["published"].mean(), "95% low": ci[0], "95% high": ci[1]})
        for lo, hi, name in BINS:
            m = y & (g > lo) & (g <= hi)
            ci = bootstrap(sub, y, fl["published"], fl["original"], m)
            res.append({"tool": d["tool"], "real password is": name, "n": int(m.sum()), "repos": sub.repo[m].nunique(),
                        **{t: fl[t][m].mean() for t in trees}, "original - published": fl["original"][m].mean() - fl["published"][m].mean(),
                        "95% low": ci[0], "95% high": ci[1]})
    r = pd.DataFrame(res)
    r.to_csv(os.path.join(out, "strata.csv"), index=False)
    md = "# Password recall by the strength of the real password\n\nScored by value.\n\n" + r.to_markdown(index=False, floatfmt=".3f")
    md += "\n\n# Robustness of the overall password drop\n\n" + pd.DataFrame(robust).to_markdown(index=False, floatfmt=".3f")
    open(os.path.join(out, "strata.md"), "w", encoding="utf-8").write(md + "\n")
    print(md)


if __name__ == "__main__":
    main(*sys.argv[1:])
