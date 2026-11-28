"""Accuracy vs cost for every scorer on an already-featurized eval run, with the Pareto frontier marked.

Adds the cheap character-model baselines we must beat: detect-secrets' gibberish filter (2-char Markov
chain) and Nostril (n-gram TF-IDF). Times each method per candidate on this machine.
    python eval/pareto.py data/synthetic.csv results/synthetic
"""
import os
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.run_eval import metrics  # noqa: E402
from llmdp_scan.features import entropy, yes_no_prompt  # noqa: E402
from llmdp_scan.stage0 import stage0  # noqa: E402


def gibberish_scorer():
    import detect_secrets.filters.gibberish as g
    from gibberish_detector.detector import Detector
    g.initialize()
    d = Detector(model=g.get_model(), threshold=3.7)
    return lambda s: d.calculate_probability_of_being_gibberish(s.lower())


def nostril_scorer():
    from nostril_detector import nonsense_detector as nd
    score = nd._tfidf_score_function(nd.dataset_from_pickle(os.path.join(os.path.dirname(nd.__file__), "ngram_data.pklz")),
                                     len_threshold=25, len_penalty_exp=0.9233, repetition_penalty_exp=0.9674)
    return lambda s: score(nd.sanitize_string(s))


def timed(fn, items):
    t = time.perf_counter()
    out = [fn(*x) for x in items]
    return np.array(out, float), (time.perf_counter() - t) / len(items)


def main(data, out):
    df = pd.read_csv(data, keep_default_na=False).merge(pd.read_csv(os.path.join(out, "features.csv")), on="id")
    y = df.label.astype(int).to_numpy()
    cands = [(s,) for s in df.candidate]
    rows = list(zip(df.prefix, df.candidate, df.closing))
    cost = {}  # seconds per candidate
    res = []

    df["entropy"], cost["entropy"] = timed(entropy, cands)
    df["gibberish"], cost["gibberish"] = timed(gibberish_scorer(), cands)
    df["nostril"], cost["nostril"] = timed(nostril_scorer(), cands)

    # The shipped decision path, timed end to end (Stage 0 + Nostril + LLM on what's left),
    # first and alone on the GPU so the other model doesn't slow it.
    from llmdp_scan.router import Router
    rt = Router()  # shipped config, including its own (smaller) model
    cands3 = list(zip(df.prefix, df.candidate, df.closing))
    rt.decide(cands3[:32])  # warm up Nostril and CUDA
    for name, b in [("router", 32), ("router (batch 1)", 1)]:
        rt.batch = b
        t = time.perf_counter()
        v = rt.decide(cands3)
        ms = (time.perf_counter() - t) / len(cands3) * 1000
        s = np.array([x[2] if x[1] == "llm" else (1e9 if x[0] else -1e9) for x in v])
        m = metrics(y, s)
        res.append({"method": name, "ms": ms, "ROC-AUC": m["ROC-AUC"], "FPR@95R": m["FPR@95R"],
                    "to_llm": np.mean([x[1] == "llm" for x in v])})
    del rt
    import torch
    torch.cuda.empty_cache()

    from llmdp_scan.dp import Scorer
    sc = Scorer()
    sc.canonical("x = \"", "warmup\"")
    canon, cost["canonical_per_char"] = timed(lambda p, c, cl: sc.canonical(p, c + cl), rows)
    df["canonical_per_char"] = canon / df.length
    _, cost["yes_no"] = timed(lambda p, c, cl: sc.yes_no(yes_no_prompt(p, c, cl)), rows)
    cost["dp_per_char"] = df.dp_seconds.mean() / 2  # features timed code + neutral DP; the CLI runs one

    s0 = df.candidate.map(lambda s: (stage0(s) or ("", ""))[0]).to_numpy()
    names = ["entropy", "gibberish", "nostril", "yes_no", "canonical_per_char", "dp_per_char"]
    for n in names:
        for staged in (False, True):
            s = df[n].to_numpy(float)
            if staged:
                s = np.where(s0 == "flag", 1e9, np.where(s0 == "skip", -1e9, s))
            m = metrics(y, s)
            res.append({"method": ("Stage 0 + " if staged else "") + n, "ms": cost[n] * 1000,
                        "ROC-AUC": m["ROC-AUC"], "FPR@95R": m["FPR@95R"]})

    r = pd.DataFrame(res).sort_values("ms")
    best = np.inf
    r["pareto"] = False
    for i in r.sort_values(["ms", "FPR@95R"]).index:  # frontier: no cheaper method with lower FPR
        if r.at[i, "FPR@95R"] < best:
            r.at[i, "pareto"], best = True, r.at[i, "FPR@95R"]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    for _, x in r.iterrows():
        staged = "Stage" in x.method or "router" in x.method
        ax.scatter(x.ms, x["FPR@95R"], c="tab:red" if x.pareto else "tab:gray", marker="o" if staged else "x")
        ax.annotate(x.method.replace("_per_char", ""), (x.ms, x["FPR@95R"]), fontsize=7,
                    xytext=(4, -9 if "batch 1" in x.method else 2),
                    textcoords="offset points")
    f = r[r.pareto].sort_values("ms")
    ax.plot(f.ms, f["FPR@95R"], c="tab:red", lw=1)
    ax.set(xscale="log", xlabel="ms per candidate (RTX 4060 laptop; char models on CPU)",
           ylabel="false-positive rate at 95% recall", title=f"{os.path.basename(data)}: accuracy vs cost (red = Pareto; o = with Stage 0)")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "pareto.png"), dpi=150)
    with open(os.path.join(out, "pareto.md"), "w", encoding="utf-8") as fh:
        fh.write(r.to_markdown(index=False, floatfmt=".3f") + "\n")
    print(r.to_markdown(index=False, floatfmt=".3f"))


if __name__ == "__main__":
    main(*sys.argv[1:3])
