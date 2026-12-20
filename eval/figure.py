"""Figure for the CredData findings: published (scrambled) values against the original ones.

    python eval/figure.py results     # reads creddata, creddata_original, creddata_original_first
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

GREY, BLUE, DARK = "#9aa0a6", "#7aa5d8", "#1f3f73"


def load(root, name):
    return pd.read_csv(os.path.join(root, name, "compare_splits.csv")).groupby("method", sort=False).mean(numeric_only=True)


def bars(ax, groups, series, ylabel, title):
    for j, (label, values, color) in enumerate(series):
        xs = [i + (j - (len(series) - 1) / 2) * 0.27 for i in range(len(groups))]
        ax.bar(xs, values, width=0.25, color=color, label=label)
        for x, v in zip(xs, values):
            ax.text(x, v + 0.012, f"{v:.2f}", ha="center", fontsize=8)
    ax.set_xticks(range(len(groups)), groups, fontsize=9)
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, 1.18)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.legend(fontsize=8, frameon=False, loc="upper left", ncol=3, columnspacing=1.0, handlelength=1.2)
    ax.set_title(title, fontsize=11, loc="left")
    ax.spines[["top", "right"]].set_visible(False)


def main(root):
    pub, inplace, first = load(root, "creddata"), load(root, "creddata_original"), load(root, "creddata_original_first")
    shipped = next(m for m in pub.index if m.startswith("llmdp-scan as shipped"))
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.3))
    methods = [("Gitleaks\ngeneric rule", "Gitleaks generic-api-key"), ("token efficiency\n+ word filter", "token efficiency + word filter"),
               ("llmdp-scan\nas shipped", shipped), ("logistic regression\non LLM scores", "logreg: same + LLM scores")]
    bars(a, [m[0] for m in methods],
         [("CredData as published (scrambled)", [pub.F1[m] for _, m in methods], GREY),
          ("original values", [first.F1[m] for _, m in methods], DARK)],
         "F1", "Scrambling flatters every scorer")
    ctx = [("token efficiency\n+ word filter", "token efficiency + word filter"), ("LLM,\nno context", "LLM guesses, no context"),
           ("LLM,\nown line", "LLM guesses, own line as context"), ("LLM,\n20 lines", "LLM guesses, 20 lines of context")]
    bars(b, [c[0] for c in ctx],
         [("published", [pub["ROC-AUC"][m] for _, m in ctx], GREY),
          ("original, every occurrence", [inplace["ROC-AUC"][m] for _, m in ctx], BLUE),
          ("original, first occurrence", [first["ROC-AUC"][m] for _, m in ctx], DARK)],
         "ROC-AUC", "Context helps on real values only at a value's first occurrence")
    fig.tight_layout()
    fig.savefig(os.path.join(root, "creddata", "findings.png"), dpi=150)


if __name__ == "__main__":
    main(sys.argv[1])
