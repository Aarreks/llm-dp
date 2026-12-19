"""Main comparison on a labeled candidate CSV (e.g. CredData): every scorer, repo-disjoint splits.

    python eval/compare.py data/creddata.csv results/creddata [--seeds 10] [--limit N] [--tune-on DIR DATA]

Each split puts half the repos in train and half in test. Thresholds, cuts and logistic regressions are
fit on train only. --tune-on fits them on another scored copy of the same rows (e.g. the published,
obfuscated CredData) and tests on this one. Writes <out>/scores.csv (resumable cache), <out>/compare.md.
"""
import argparse
import os
import sys
import time

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.scorers import SCORERS  # noqa: E402
from eval.rehumanize import is_human_shaped  # noqa: E402
from llmdp_scan.router import LLM_THRESHOLD, MODEL, max_cost_per_char, word_like  # noqa: E402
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


def score_all(df, path):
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
KW_LR = "logreg: name keywords + token eff + entropy (no LLM)"
LLM_NONE = "LLM cost/char, no context"
LLM_LINE = "LLM cost/char, own line as context"
LLM_FULL = "LLM cost/char, 20 lines of context"
LLM_S0 = "Stage 0 + LLM cost/char, 20 lines"
SHIPPED = f"llmdp-scan as shipped (same, fixed threshold {LLM_THRESHOLD})"
ROUTER = "same + Nostril word filter (old router)"
ROUTER_SLOT = "same + word filter only where slot <= 0"
GUESS = "LLM total surprisal, 20 lines"
SLOT = "slot only (value-blind LLM)"
VAL_LR = "logreg: keywords + token eff + LLM value scores"
ALL_LR = "logreg: everything incl. slot"


def fixed_methods(d):
    """Train-independent scores. Higher = more secret-like."""
    n = d.candidate.str.len()
    norm = n * d.candidate.map(max_cost_per_char)
    llm = (d.llm_cost / norm).to_numpy()
    s0, wl, slot = d.s0.to_numpy(), d.word_like.to_numpy(), d.slot.to_numpy()
    staged = lambda s: np.where(s0 == "flag", BIG, np.where(s0 == "skip", -BIG, s))
    return {
        GITLEAKS: d.gitleaks_generic.to_numpy(),
        "Shannon entropy": d.entropy.to_numpy(),
        "token efficiency (cl100k)": d.token_eff_cl100k.to_numpy(),
        TOKEFF: np.where(wl, -BIG, d.token_eff_cl100k),
        LLM_NONE: (d.llm_cost_none / norm).to_numpy(),
        LLM_LINE: (d.llm_cost_line / norm).to_numpy(),
        LLM_FULL: llm,
        LLM_S0: staged(llm),
        SHIPPED: staged(llm),
        ROUTER: staged(np.where(wl, -BIG, llm)),
        ROUTER_SLOT: staged(np.where(wl & (slot <= 0), -BIG, llm)),
        GUESS: d.llm_cost.to_numpy(),
        SLOT: slot,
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
    everything = val.assign(slot=d.slot, slot_secret=d.slot_secret, slot_other=d.slot_other, slot_entropy=d.slot_entropy)
    return {KW_LR: kw.to_numpy(), VAL_LR: val.to_numpy(), ALL_LR: everything.to_numpy()}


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
    return {"precision": tp / max(1, p.sum()), "recall": rec, "F1": 2 * tp / max(1, y.sum() + p.sum()),
            "precision@6%": rec * BASE_RATE / max(1e-12, rec * BASE_RATE + fpr * (1 - BASE_RATE)),
            "PR-AUC": average_precision_score(y, np.clip(s, -BIG, BIG)), "FPR@95R": (s[~y] >= t95).mean()}


def load(data, out, limit=None, ids=None):
    df = pd.read_csv(data, keep_default_na=False)
    n0 = len(df)
    df = df[df.candidate.str.len().between(1, MAX_LEN)]
    too_long = n0 - len(df)
    if ids is not None:
        df = df[df.id.isin(ids)]
    if limit:
        df = df.sample(n=min(limit, len(df)), random_state=0)
    d, ms = score_all(df, os.path.join(out, "scores.csv"))
    d["s0"] = d.s0.fillna("")
    return d.sort_values("id").reset_index(drop=True), ms, too_long


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--tune-on", nargs=2, metavar=("DIR", "DATA"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    d, ms, dropped = load(a.data, a.out, a.limit)
    dt = load(a.tune_on[1], a.tune_on[0], ids=set(d.id))[0] if a.tune_on else d   # rows used for fitting
    assert (d.id == dt.id).all()
    y = d.label.astype(int).to_numpy().astype(bool)
    M, Mt, X, Xt = fixed_methods(d), fixed_methods(dt), features(d), features(dt)
    to_llm = ((d.s0 == "") & ~d.word_like).mean()
    cheap = ms["token_eff_cl100k"] + ms["stage0+nostril"]
    slot_ms = ms.get("llm+slot", float("nan"))
    cost = {GITLEAKS: ms["gitleaks_generic"], "Shannon entropy": ms["entropy"],
            "token efficiency (cl100k)": ms["token_eff_cl100k"], TOKEFF: cheap, KW_LR: cheap,
            LLM_NONE: ms["llm_line"], LLM_LINE: ms["llm_line"], LLM_FULL: ms["llm"], LLM_S0: ms["llm"], SHIPPED: ms["llm"],
            ROUTER: ms["stage0+nostril"] + to_llm * ms["llm"], ROUTER_SLOT: slot_ms, GUESS: ms["llm"],
            SLOT: slot_ms, VAL_LR: cheap + ms["llm"], ALL_LR: cheap + slot_ms}
    names = list(M) + list(X)
    human = d.candidate.map(is_human_shaped).to_numpy() & y   # same rows before and after rehumanizing
    native = {GITLEAKS: 3.5, SHIPPED: LLM_THRESHOLD}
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
            for cat in ("Password", "Key", "UUID"):
                pos = te & y & (cats == cat)
                row[f"recall {cat}"] = (s[pos] >= t).mean()
            row["recall, human-shaped passwords"] = (s[te & human] >= t).mean()
            res.append(row)
            if seed == 0:
                flags0[k], te0 = te & (s >= t), te
    r = pd.DataFrame(res)
    cols = [c for c in r.columns if c not in ("method", "seed")]
    agg = r.groupby("method", sort=False)[cols].agg(["mean", "std"])
    main_cols = ["precision", "recall", "F1", "precision@6%", "PR-AUC", "FPR@95R"]
    fmt = lambda k, c: f"{agg.loc[k, (c, 'mean')]:.3f} ± {agg.loc[k, (c, 'std')]:.3f}"
    table = pd.DataFrame({c: [fmt(k, c) for k in names] for c in main_cols}, index=names)
    table["ms/cand"] = [f"{cost[k]:.3f}" for k in names]
    extra = pd.DataFrame({c: [fmt(k, c) for k in names] for c in cols if c.startswith("recall ") or c.startswith("recall,")},
                         index=names)

    show = [GITLEAKS, TOKEFF, LLM_NONE, LLM_LINE, SHIPPED, ROUTER, VAL_LR]
    pc = []
    for cat in pd.Series(cats[te0]).value_counts().index[:10]:
        for lab in (1, 0):
            mask = te0 & (cats == cat) & (y == bool(lab))
            if mask.sum() >= 20:
                pc.append({"category": cat, "label": "secret (recall)" if lab else "non-secret (flag rate)",
                           "n": int(mask.sum()), **{k: f"{flags0[k][mask].mean():.2f}" for k in show}})
    stem = "compare_tuned_on_published" if a.tune_on else "compare"
    with open(os.path.join(a.out, stem + ".md"), "w", encoding="utf-8") as f:
        f.write(f"# {os.path.basename(a.data)}: {len(d)} candidates ({y.mean():.1%} secrets), "
                f"{d.repo.nunique()} repos (random sample; {dropped} of the full set dropped for length > {MAX_LEN})\n\n")
        f.write(f"Mean ± std over {a.seeds} repo-disjoint 50/50 splits. Thresholds and regressions are fit on the "
                f"train half{' of ' + a.tune_on[0] if a.tune_on else ''} for F1 (Gitleaks and the shipped scanner use "
                f"their fixed thresholds). Human-shaped = true credentials whose class mask looks like Word, Word123 or "
                f"word-word ({human.sum()} of {y.sum()}). "
                f"precision@6% reweights to a 6% positive rate. LLM: {MODEL}; the router sends {to_llm:.0%} of "
                f"candidates to it and its ms is estimated from parts.\n\n")
        f.write(table.to_markdown() + "\n\n## Recall by slice\n\n" + extra.to_markdown())
        f.write("\n\n## Per category (split 0, test half)\n\n" + pd.DataFrame(pc).to_markdown(index=False) + "\n")
    r.to_csv(os.path.join(a.out, stem + "_splits.csv"), index=False)
    print(open(os.path.join(a.out, stem + ".md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
