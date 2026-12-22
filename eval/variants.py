"""How do scores change with the way true credentials are written? Same rows, same labels, different text.

    python eval/variants.py results/creddata_variants published=data/creddata.csv:results/creddata \
        consistent=/private/consistent.csv:results/creddata_consistent ... original=/private/original.csv:results/creddata_original

Each variant must already be scored by compare.py. Thresholds are tuned on the FIRST variant (the published
benchmark) and applied to all, which is what calibrating a scanner on the benchmark does. Variants named
`x, first` are compared with `original, first`; the others with `original`.
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.compare import (BIG, GITLEAKS, LLM_FULL, LLM_NONE, SHIPPED, TOKEFF, fixed_methods, tune)  # noqa: E402
from llmdp_scan.router import THRESHOLD  # noqa: E402

METHODS = [GITLEAKS, "Shannon entropy", "token efficiency (cl100k)", TOKEFF, LLM_NONE, LLM_FULL, SHIPPED]


def main(out, *specs):
    os.makedirs(out, exist_ok=True)
    data = {}
    for spec in specs:
        name, rest = spec.split("=", 1)
        csv_path, scores = rest.rsplit(":", 1)
        d = pd.read_csv(csv_path, keep_default_na=False, usecols=["id", "category", "label", "candidate"])   # contexts are huge
        d = d.merge(pd.read_csv(os.path.join(scores, "scores.csv")), on="id")
        data[name] = d.assign(s0=d.s0.fillna(""))
    ids = set.intersection(*[set(d.id) for d in data.values()])
    data = {k: d[d.id.isin(ids)].sort_values("id").reset_index(drop=True) for k, d in data.items()}
    base = next(iter(data.values()))
    y = base.label.astype(int).to_numpy().astype(bool)
    pw = (base.category.str.split(":").str[0] == "Password").to_numpy() & y
    M = {k: fixed_methods(d) for k, d in data.items()}
    fixed = {GITLEAKS: 3.5, SHIPPED: THRESHOLD}
    thr = {m: fixed.get(m) or tune(y, M[next(iter(data))][m])[0] for m in METHODS}
    rows = []
    for k in data:
        for m in METHODS:
            s = M[k][m]
            p = s >= thr[m]
            rows.append({"variant": k, "method": m, "ROC-AUC": roc_auc_score(y, np.clip(s, -BIG, BIG)),
                         "F1": 2 * (p & y).sum() / max(1, p.sum() + y.sum()), "recall": p[y].mean(),
                         "precision": (p & y).sum() / max(1, p.sum()), "recall, passwords": p[pw].mean()})
    r = pd.DataFrame(rows)
    r.to_csv(os.path.join(out, "variants.csv"), index=False)
    with open(os.path.join(out, "variants.md"), "w", encoding="utf-8") as f:
        f.write(f"# Same {len(base)} candidates ({y.mean():.1%} true), true credentials written {len(data)} ways\n\n"
                f"Thresholds tuned for F1 on `{next(iter(data))}` and applied everywhere (Gitleaks and the shipped scanner "
                f"use their fixed ones).\n\n")
        for col in ("ROC-AUC", "F1", "recall, passwords"):
            t = r.pivot(index="method", columns="variant", values=col).loc[METHODS, list(data)]
            f.write(f"## {col}\n\n{t.to_markdown(floatfmt='.3f')}\n\n")
        auc = r.pivot(index="method", columns="variant", values="ROC-AUC").loc[METHODS, list(data)]
        f1 = r.pivot(index="method", columns="variant", values="F1").loc[METHODS, list(data)]
        f.write("## Distance from the original values (mean absolute gap over the methods above)\n\n")
        gap = []
        for k in data:
            ref = "original, first" if k.endswith(", first") else "original"
            if ref in data and k != ref:
                gap.append({"variant": k, "compared with": ref, "ROC-AUC gap": (auc[k] - auc[ref]).abs().mean(),
                            "F1 gap": (f1[k] - f1[ref]).abs().mean(), "largest F1 gap": (f1[k] - f1[ref]).abs().max()})
        f.write(pd.DataFrame(gap).to_markdown(index=False, floatfmt=".3f") + "\n")
    print(open(os.path.join(out, "variants.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main(*sys.argv[1:])
