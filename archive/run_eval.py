"""Score a labeled candidate CSV and report metrics for LLM-DP vs baselines.

Input columns: id, repo, category, label (0/1), candidate, prefix, closing.
    python archive/run_eval.py data/synthetic.csv archive/results [--limit N] [--model M] [--cap 2.5]
Writes <out>/features.csv (resumable) and <out>/metrics.md.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llmdp_scan.stage0 import stage0  # noqa: E402

LR_FEATURES = ["dp_per_char", "entropy", "length", "context_gain"]


def featurize(df, path, model, cap):
    from llmdp_scan.dp import DEFAULT_MODEL, Scorer
    from llmdp_scan.features import score
    done = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame(columns=["id"])
    todo = df[~df.id.isin(done.id)].sample(frac=1, random_state=0)  # shuffled so partial runs stay balanced
    if len(todo):
        scorer = Scorer(model or DEFAULT_MODEL)
        for k, r in enumerate(todo.itertuples(), 1):
            f = score(scorer, r.prefix, r.candidate, r.closing, cap=cap, baselines=True)
            pd.DataFrame([{"id": r.id, **f}]).to_csv(path, mode="a", header=not os.path.exists(path), index=False)
            if k % 25 == 0:
                print(f"{k}/{len(todo)}", flush=True)
    return df.merge(pd.read_csv(path), on="id")


def fpr_at_recall(y, s, recall=0.95):
    t = np.quantile(s[y == 1], 1 - recall)
    return float((s[y == 0] >= t).mean())


def metrics(y, s):
    ok = np.isfinite(s)
    y, s = y[ok], s[ok]
    if len(set(y)) < 2:
        return {"n": len(y), "PR-AUC": np.nan, "ROC-AUC": np.nan, "FPR@95R": np.nan}
    return {"n": len(y), "PR-AUC": average_precision_score(y, s), "ROC-AUC": roc_auc_score(y, s),
            "FPR@95R": fpr_at_recall(y, s)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--model")
    ap.add_argument("--cap", type=float, help="also compute the capped DP score with this C")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    df = pd.read_csv(a.data, keep_default_na=False)
    if a.limit:
        df = df.sample(n=min(a.limit, len(df)), random_state=0)
    df = featurize(df, os.path.join(a.out, "features.csv"), a.model, a.cap)
    y = df.label.astype(int).to_numpy()

    # Out-of-fold logistic regression, folds split by repo so no repo is in both train and test.
    folds = min(5, df.repo.nunique())
    lr = np.zeros(len(df))
    for tr, te in GroupKFold(folds).split(df, y, df.repo):
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(df.iloc[tr][LR_FEATURES], y[tr])
        lr[te] = m.predict_proba(df.iloc[te][LR_FEATURES])[:, 1]
    df["logreg"] = lr
    df["dp_neutral_per_char"] = (df.dp_cost + df.context_gain) / df.length
    # Full pipeline: Stage 0 decides when it can, LLM-DP otherwise.
    s0 = df.candidate.map(lambda s: (stage0(s) or ("", ""))[0])
    df["pipeline"] = np.where(s0 == "flag", np.inf, np.where(s0 == "skip", -np.inf, df.dp_per_char))
    df["pipeline"] = df.pipeline.replace([np.inf, -np.inf], [1e9, -1e9])

    scores = ["entropy", "canonical_per_char", "yes_no", "dp_neutral_per_char", "dp_per_char", "capped_per_char",
              "context_gain",
              "logreg", "pipeline"]
    scores = [c for c in scores if c in df]
    overall = pd.DataFrame({c: metrics(y, df[c].to_numpy(float)) for c in scores}).T
    # Per-category AUC needs both labels, so compare each category against all opposite-label rows.
    d = df.reset_index(drop=True)
    vs = {}
    for cat, g in d.groupby("category"):
        other = d[d.label != g.label.iloc[0]]
        sub = pd.concat([g, other])
        vs[cat] = {c: metrics(sub.label.to_numpy(int), sub[c].to_numpy(float))["ROC-AUC"]
                   for c in ["entropy", "dp_per_char", "pipeline"]}
    by_cat = pd.DataFrame(vs).T
    gap = (df.dp_per_char - df.canonical_per_char).groupby(df.label).mean()
    timing = df.dp_seconds.describe(percentiles=[0.5, 0.99])

    with open(os.path.join(a.out, "metrics.md"), "w", encoding="utf-8") as f:
        f.write(f"# {os.path.basename(a.data)}: {len(df)} candidates, {int(y.sum())} secrets\n\n")
        f.write("Higher score = more secret-like. FPR@95R = false-positive rate at 95% recall.\n\n")
        f.write(overall.to_markdown(floatfmt=".3f") + "\n\n")
        f.write("## ROC-AUC per category (category vs all rows of the other label)\n\n")
        f.write(by_cat.to_markdown(floatfmt=".3f") + "\n\n")
        f.write("## Canonical minus DP cost per char, by label (H3)\n\n")
        f.write(f"non-secret {-gap.get(0, np.nan):.3f}, secret {-gap.get(1, np.nan):.3f}\n\n")
        f.write("## Latency (code + neutral DP, seconds per candidate)\n\n")
        f.write(f"p50 {timing['50%']:.2f}, p99 {timing['99%']:.2f}\n")
    print(open(os.path.join(a.out, "metrics.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
