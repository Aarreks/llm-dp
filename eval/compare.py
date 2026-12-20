"""Main comparison on a labeled candidate CSV (e.g. CredData): every scorer, repo-disjoint splits.

    python eval/compare.py data/creddata.csv results/creddata [--seeds 10] [--limit N] [--slot]
                           [--same-rows-as DIR] [--tune-on DIR DATA]

Each split puts half the repos in train and half in test. Thresholds and logistic regressions are fit on
train only. --tune-on fits them on another scored copy of the same rows (e.g. CredData as published) and
tests on this one. Writes <out>/scores.csv (cache), <out>/compare.md, <out>/compare_splits.csv.
"""
import argparse
import os
import sys
import time

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.scorers import SCORERS, is_human_shaped, word_like  # noqa: E402
from llmdp_scan.router import MODEL, THRESHOLD, combine, max_cost_per_char  # noqa: E402
from llmdp_scan.stage0 import stage0  # noqa: E402

MAX_LEN = 300           # longer values (blobs, single-line keys) are dropped and counted
MAX_PREFIX_CHARS = 1500  # cap context so long or minified files don't blow up GPU memory
BASE_RATE = 0.06        # CredData paper's positive rate over all labeled lines
BIG = 1e9


def context_costs(sc, rows):
    """LLM cost of each value with less context: none (neutral prompt) and the value's own line only."""
    from llmdp_scan.features import neutral_prompt
    tgt = [s + (c or "") for _, s, c in rows]
    none = sc.canonical_many([(neutral_prompt(p), t) for (p, _, _), t in zip(rows, tgt)], batch=32)
    t0 = time.perf_counter()
    line = sc.canonical_many([(p.rsplit("\n", 1)[-1][-MAX_PREFIX_CHARS:], t) for (p, _, _), t in zip(rows, tgt)], batch=32)
    return none, line, (time.perf_counter() - t0) / max(1, len(rows)) * 1000


def score_all(df, path, slot=False):
    if os.path.exists(path):
        cached = pd.read_csv(path)
        if set(df.id) <= set(cached.id):
            ms = pd.read_csv(path.replace(".csv", "_ms.csv")).iloc[0].to_dict()
            return df.merge(cached, on="id"), ms
    rows = list(zip(df.prefix, df.candidate, df.closing))
    out, ms = pd.DataFrame({"id": df.id}), {}
    for name, fn in SCORERS.items():
        fn(*rows[0])
        t = time.perf_counter()
        out[name] = [fn(*r) for r in rows]
        ms[name] = (time.perf_counter() - t) / len(rows) * 1000
        print(f"{name}: {ms[name]:.3f} ms", flush=True)
    t = time.perf_counter()
    out["s0"] = [(stage0(s) or ("", ""))[0] for s in df.candidate]
    out["word_like"] = [word_like(s) for s in df.candidate]
    ms["stage0+nostril"] = (time.perf_counter() - t) / len(rows) * 1000
    from llmdp_scan.dp import Scorer
    from llmdp_scan.slot import SECRET, SlotScorer, _lse
    sc = Scorer(MODEL)
    items = [(p[-MAX_PREFIX_CHARS:], s + (c or "")) for p, s, c in rows]
    sub = items[:400]
    sc.canonical_many(sub[:64], batch=8)
    t = time.perf_counter()
    sc.canonical_many(sub, batch=8)
    ms["llm"] = (time.perf_counter() - t) / len(sub) * 1000   # value score alone, batched
    if not slot:
        t, costs = time.perf_counter(), []
        for i in range(0, len(items), 1000):
            costs += sc.canonical_many(items[i:i + 1000], batch=8)
            print(f"llm {len(costs)}/{len(items)} ({time.perf_counter() - t:.0f}s)", flush=True)
        out["llm_cost"] = costs
        out["llm_cost_none"], out["llm_cost_line"], ms["llm_line"] = context_costs(sc, rows)
        out.to_csv(path, index=False)
        pd.DataFrame([ms]).to_csv(path.replace(".csv", "_ms.csv"), index=False)
        return df.merge(out, on="id"), ms
    # One pass per candidate: prefix forward once, then the value and the slot placeholders off its KV cache.
    sl = SlotScorer(sc)
    part = path.replace(".csv", "_llm_partial.csv")
    done = pd.read_csv(part) if os.path.exists(part) else pd.DataFrame(columns=["id"])
    seen = set(done.id)
    t, buf, n_new = time.perf_counter(), [], 0
    for rid, (pre, tgt) in zip(df.id, items):
        if rid in seen:
            continue
        slot, fam, ent, cost = sl.score(pre, tgt)
        buf.append({"id": rid, "llm_cost": cost, "slot": slot, "slot_secret": _lse(fam[:len(SECRET)]),
                    "slot_other": _lse(fam[len(SECRET):]), "slot_entropy": ent,
                    **{f"fam{i}": round(v, 3) for i, v in enumerate(fam)}})
        n_new += 1
        if len(buf) == 500:
            pd.DataFrame(buf).to_csv(part, mode="a", header=not os.path.exists(part), index=False)
            buf = []
            print(f"llm+slot {n_new} new ({time.perf_counter() - t:.0f}s)", flush=True)
    if buf:
        pd.DataFrame(buf).to_csv(part, mode="a", header=not os.path.exists(part), index=False)
    if n_new:
        ms["llm+slot"] = (time.perf_counter() - t) / n_new * 1000
    out = out.merge(pd.read_csv(part), on="id")
    out["llm_cost_none"], out["llm_cost_line"], ms["llm_line"] = context_costs(sc, rows)
    print(f"llm: {ms['llm']:.2f} ms; llm+slot: {ms.get('llm+slot', float('nan')):.1f} ms", flush=True)
    out.to_csv(path, index=False)
    pd.DataFrame([ms]).to_csv(path.replace(".csv", "_ms.csv"), index=False)
    return df.merge(out, on="id"), ms


SLOT_KW = r"(?i)(key|secret|token|pass|pwd|auth|cred|api|private|bearer)"
NOT_SLOT_KW = r"(?i)(hash|sha\d*|md5|checksum|digest|integrity|commit|uuid|guid|\bid\b|_id\b|nonce|salt|version)"
GITLEAKS = "Gitleaks generic-api-key"
TOKEFF = "token efficiency + word filter"
LLM_NONE = "LLM guesses, no context"
LLM_LINE = "LLM guesses, own line as context"
LLM_FULL = "LLM guesses, 20 lines of context"
PER_CHAR = "LLM randomness, 20 lines (cost per char / random)"
SHIPPED = "llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds)"
KW_LR = "logreg: name keywords + token eff + entropy (no LLM)"
VAL_LR = "logreg: same + LLM scores"
SLOT = "slot only (value-blind LLM)"
ALL_LR = "logreg: same + LLM scores + slot"


def fixed_methods(d):
    """Train-independent scores. Higher = more secret-like. LLM guesses = total -log10 P(value | context)."""
    n = d.candidate.str.len()
    s0, wl = d.s0.to_numpy(), d.word_like.to_numpy()
    total = d.llm_cost.to_numpy()
    return {
        GITLEAKS: d.gitleaks_generic.to_numpy(),
        "Shannon entropy": d.entropy.to_numpy(),
        "token efficiency (cl100k)": d.token_eff_cl100k.to_numpy(),
        TOKEFF: np.where(wl, -BIG, d.token_eff_cl100k),
        "number of tokens (cl100k)": (n * d.token_eff_cl100k).to_numpy(),
        LLM_NONE: d.llm_cost_none.to_numpy(),
        LLM_LINE: d.llm_cost_line.to_numpy(),
        LLM_FULL: total,
        PER_CHAR: (d.llm_cost / (n * d.candidate.map(max_cost_per_char))).to_numpy(),
        SHIPPED: np.where(s0 == "flag", BIG, np.where(s0 == "skip", -BIG, [combine(g, t) for g, t in zip(total, d.candidate)])),
        **({SLOT: d.slot.to_numpy()} if "slot" in d else {}),
    }


def features(d):
    line = d.prefix.str.rsplit("\n", n=1).str[-1]
    n = d.candidate.str.len()
    kw = pd.DataFrame({
        "token_eff": d.token_eff_cl100k, "entropy": d.entropy, "log_len": np.log(n),
        "word_like": d.word_like.astype(float), "s0_flag": (d.s0 == "flag").astype(float),
        "s0_skip": (d.s0 == "skip").astype(float), "slot_kw": line.str.contains(SLOT_KW).astype(float),
        "not_slot_kw": line.str.contains(NOT_SLOT_KW).astype(float)})
    llm_raw = d.llm_cost / n
    val = kw.assign(llm_raw=llm_raw, llm_norm=llm_raw / d.candidate.map(max_cost_per_char), llm_total=d.llm_cost)
    out = {KW_LR: kw.to_numpy(), VAL_LR: val.to_numpy()}
    if "slot" in d:
        out[ALL_LR] = val.assign(slot=d.slot, slot_secret=d.slot_secret, slot_other=d.slot_other,
                                 slot_entropy=d.slot_entropy).to_numpy()
    return out


def tune(y, s, native=None):
    """(F1-optimal threshold, threshold that keeps 95% of secrets), both on the rows given."""
    live = s[s > -BIG / 2]
    cand = np.unique(np.quantile(live, np.linspace(0, 1, 201))) if len(live) else np.array([BIG])
    f1 = lambda t: 2 * (y & (s >= t)).sum() / max(1, y.sum() + (s >= t).sum())
    return (native if native is not None else max(cand, key=f1)), np.quantile(s[y], 0.05)


def evaluate(y, s, t, t95):
    p = s >= t
    tp, fp = (y & p).sum(), (~y & p).sum()
    rec, fpr = tp / max(1, y.sum()), fp / max(1, (~y).sum())
    clipped = np.clip(s, -BIG, BIG)
    return {"precision": tp / max(1, p.sum()), "recall": rec, "F1": 2 * tp / max(1, y.sum() + p.sum()),
            "precision@6%": rec * BASE_RATE / max(1e-12, rec * BASE_RATE + fpr * (1 - BASE_RATE)),
            "ROC-AUC": roc_auc_score(y, clipped), "PR-AUC": average_precision_score(y, clipped),
            "FPR@95R": (s[~y] >= t95).mean()}


def bootstrap_gap(d, y, a, b, n=300):
    """ROC-AUC(a) - ROC-AUC(b) on all rows, resampling whole repos: median and 95% interval."""
    groups = [g.to_numpy() for _, g in pd.Series(np.arange(len(d))).groupby(d.repo.to_numpy())]
    rng, gaps = np.random.default_rng(0), []
    for _ in range(n):
        idx = np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))])
        gaps.append(roc_auc_score(y[idx], np.clip(a[idx], -BIG, BIG)) - roc_auc_score(y[idx], np.clip(b[idx], -BIG, BIG)))
    return np.quantile(gaps, [0.5, 0.025, 0.975])


def load(data, out, limit=None, ids=None, slot=False):
    df = pd.read_csv(data, keep_default_na=False)
    n0 = len(df)
    df = df[df.candidate.str.len().between(1, MAX_LEN)]
    too_long = n0 - len(df)
    if ids is not None:
        df = df[df.id.isin(ids)]
    if limit:
        df = df.sample(n=min(limit, len(df)), random_state=0)
    d, ms = score_all(df, os.path.join(out, "scores.csv"), slot)
    d["s0"] = d.s0.fillna("")
    return d.sort_values("id").reset_index(drop=True), ms, too_long


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--tune-on", nargs=2, metavar=("DIR", "DATA"))
    ap.add_argument("--same-rows-as", metavar="DIR", help="use the rows already scored in DIR")
    ap.add_argument("--slot", action="store_true", help="also run value-blind slot typing (7x slower)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ids = set(pd.read_csv(os.path.join(a.same_rows_as, "scores.csv"), usecols=["id"]).id) if a.same_rows_as else None
    d, ms, dropped = load(a.data, a.out, a.limit, ids, a.slot)
    dt = load(a.tune_on[1], a.tune_on[0], ids=set(d.id))[0] if a.tune_on else d   # rows used for fitting
    assert (d.id == dt.id).all()
    y = d.label.astype(int).to_numpy().astype(bool)
    M, Mt, X, Xt = fixed_methods(d), fixed_methods(dt), features(d), features(dt)
    cheap = ms["token_eff_cl100k"] + ms["stage0+nostril"]
    slot_ms = ms.get("llm+slot", float("nan"))
    cost = {GITLEAKS: ms["gitleaks_generic"], "Shannon entropy": ms["entropy"],
            "token efficiency (cl100k)": ms["token_eff_cl100k"], TOKEFF: cheap,
            "number of tokens (cl100k)": ms["token_eff_cl100k"], LLM_NONE: ms["llm_line"], LLM_LINE: ms["llm_line"],
            LLM_FULL: ms["llm"], SHIPPED: ms["llm"], PER_CHAR: ms["llm"], KW_LR: cheap, VAL_LR: cheap + ms["llm"],
            SLOT: slot_ms, ALL_LR: cheap + slot_ms}
    names = list(M) + list(X)
    human = d.candidate.map(is_human_shaped).to_numpy() & y   # the class mask survives CredData's scrambling
    native = {GITLEAKS: 3.5, SHIPPED: THRESHOLD}
    cats = d.category.str.split(":").str[0].to_numpy()
    repos = d.repo.unique()
    res, flags0, te0 = [], {}, None
    for seed in range(a.seeds):
        rng = np.random.default_rng(seed)
        tr = d.repo.isin(set(rng.choice(repos, len(repos) // 2, replace=False))).to_numpy()
        te = ~tr
        for k in names:
            if k in X:   # logistic regression fit on the train half
                m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(Xt[k][tr], y[tr])
                st, s = m.decision_function(Xt[k]), m.decision_function(X[k])
            else:
                st, s = Mt[k], M[k]
            t, t95 = tune(y[tr], st[tr], native=native.get(k))
            row = {"method": k, "seed": seed, **evaluate(y[te], s[te], t, t95)}
            for cat in ("Password", "Key"):
                row[f"recall {cat}"] = (s[te & y & (cats == cat)] >= t).mean()
            row["recall, human-shaped passwords"] = (s[te & human] >= t).mean()
            res.append(row)
            if seed == 0:
                flags0[k], te0 = te & (s >= t), te
    r = pd.DataFrame(res)
    cols = [c for c in r.columns if c not in ("method", "seed")]
    agg = r.groupby("method", sort=False)[cols].agg(["mean", "std"])
    fmt = lambda k, c: f"{agg.loc[k, (c, 'mean')]:.3f} ± {agg.loc[k, (c, 'std')]:.3f}"
    main_cols = ["precision", "recall", "F1", "ROC-AUC", "PR-AUC", "FPR@95R", "precision@6%"]
    table = pd.DataFrame({c: [fmt(k, c) for k in names] for c in main_cols}, index=names)
    table["ms/cand"] = [f"{cost[k]:.3f}" for k in names]
    extra = pd.DataFrame({c: [fmt(k, c) for k in names] for c in cols if c.startswith("recall")}, index=names)
    gap = bootstrap_gap(d, y, M[SHIPPED], M[TOKEFF])

    show = [GITLEAKS, TOKEFF, LLM_NONE, LLM_FULL, SHIPPED, VAL_LR]
    pc = []
    for cat in pd.Series(cats[te0]).value_counts().index[:10]:
        for lab in (1, 0):
            mask = te0 & (cats == cat) & (y == bool(lab))
            if mask.sum() >= 20:
                pc.append({"category": cat, "label": "secret (recall)" if lab else "non-secret (flag rate)",
                           "n": int(mask.sum()), **{k: f"{flags0[k][mask].mean():.2f}" for k in show}})
    stem = "compare_tuned_on_published" if a.tune_on else "compare"
    with open(os.path.join(a.out, stem + ".md"), "w", encoding="utf-8") as f:
        f.write(f"# {os.path.basename(a.data)}: {len(d)} candidates ({y.mean():.1%} secrets), {d.repo.nunique()} repos\n\n")
        f.write(f"Mean ± std over {a.seeds} splits with train and test repos disjoint. Thresholds and regressions are fit "
                f"on the train half{' of ' + a.tune_on[0] if a.tune_on else ''} for F1; Gitleaks and the shipped scanner use "
                f"their fixed thresholds. LLM guesses = -log10 P(value | context) under {MODEL}. precision@6% reweights to "
                f"a 6% positive rate. Human-shaped = true credentials whose class mask looks like Word, Word123 or "
                f"word-word ({human.sum()} of {y.sum()}). {dropped} values longer than {MAX_LEN} chars were dropped.\n\n")
        f.write(f"ROC-AUC gap, shipped scanner minus {TOKEFF}, all rows, repos resampled: "
                f"{gap[0]:+.3f} (95% interval {gap[1]:+.3f} to {gap[2]:+.3f}).\n\n")
        f.write(table.to_markdown() + "\n\n## Recall by slice\n\n" + extra.to_markdown())
        f.write("\n\n## Per category (split 0, test half)\n\n" + pd.DataFrame(pc).to_markdown(index=False) + "\n")
    r.to_csv(os.path.join(a.out, stem + "_splits.csv"), index=False)
    print(open(os.path.join(a.out, stem + ".md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
