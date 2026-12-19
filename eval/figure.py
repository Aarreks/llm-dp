"""Figure for the CredData findings: what context buys, and what happens when scrambled passwords are restored.

    python eval/figure.py results     # reads creddata, creddata_rehumanized, creddata_cliche; writes creddata/findings.png
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

GREY, BLUE, DARK = "#9aa0a6", "#3b6fb6", "#1f3f73"


def load(path):
    return pd.read_csv(path).groupby("method", sort=False).agg(["mean", "std"])


def main(root):
    pub = load(os.path.join(root, "creddata", "compare_splits.csv"))
    com = load(os.path.join(root, "creddata_rehumanized", "compare_tuned_on_published_splits.csv"))
    cli = load(os.path.join(root, "creddata_cliche", "compare_tuned_on_published_splits.csv"))
    shipped = next(m for m in pub.index if m.startswith("llmdp-scan as shipped"))
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1, 1.25]})

    rows = [("token\nefficiency", "token efficiency (cl100k)", GREY),
            ("LLM,\nno context", "LLM cost/char, no context", BLUE), ("LLM,\nown line", "LLM cost/char, own line as context", BLUE),
            ("LLM,\n20 lines", "LLM cost/char, 20 lines of context", DARK)]
    vals = [pub.loc[m, ("FPR@95R", "mean")] for _, m, _ in rows]
    errs = [pub.loc[m, ("FPR@95R", "std")] for _, m, _ in rows]
    a.bar(range(len(rows)), vals, yerr=errs, color=[c for *_, c in rows], capsize=3, error_kw={"lw": 1})
    for i, (v, e) in enumerate(zip(vals, errs)):
        a.text(i, v + e + 0.03, f"{v:.0%}", ha="center", fontsize=10)
    a.set_xticks(range(len(rows)), [r[0] for r in rows], fontsize=9)
    a.set_ylabel("false positives at 95% recall")
    a.set_ylim(0, 0.8)
    a.set_yticks([0, 0.25, 0.5, 0.75], ["0%", "25%", "50%", "75%"])
    a.set_title("Context is what cuts false positives\n(CredData as published)", fontsize=11, loc="left")

    methods = [("token efficiency", "token efficiency (cl100k)"), ("token efficiency\n+ word filter", "token efficiency + word filter"),
               ("LLM + word filter\n(old router)", "same + Nostril word filter (old router)"), ("llmdp-scan\nas shipped", shipped)]
    col = "recall, human-shaped passwords"
    for j, (lab, src, c) in enumerate([("as published (scrambled)", pub, GREY), ("restored: common words", com, BLUE),
                                       ("restored: cliché passwords", cli, DARK)]):
        v = [src.loc[m, (col, "mean")] for _, m in methods]
        xs = [i + (j - 1) * 0.27 for i in range(len(methods))]
        b.bar(xs, v, width=0.25, color=c, label=lab)
        for x, y in zip(xs, v):
            b.text(x, y + 0.02, f"{y:.0%}", ha="center", fontsize=8)
    b.set_xticks(range(len(methods)), [m[0] for m in methods], fontsize=9)
    b.set_ylabel("recall on human-shaped true passwords")
    b.set_ylim(0, 1.25)
    b.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    b.legend(fontsize=8, frameon=False, loc="upper left", ncol=3, columnspacing=1.0, handlelength=1.2)
    b.set_title("Scrambling hides that randomness scorers miss human passwords", fontsize=11, loc="left")
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(root, "creddata", "findings.png"), dpi=150)
    out = pd.DataFrame({"published": pub[(col, "mean")], "common": com[(col, "mean")], "cliche": cli[(col, "mean")],
                        "F1 published": pub[("F1", "mean")], "F1 common": com[("F1", "mean")], "F1 cliche": cli[("F1", "mean")],
                        "prec common": com[("precision", "mean")]})
    print(out.round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
