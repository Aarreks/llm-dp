"""Main figure: password recall per detector, benchmark as published against the real values.

    python eval/figure_detectors.py results      # writes results/creddata_tools/detectors.png
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

LIGHT, DARK, INK, MUTED, GRID = "#84b9f3", "#0f4a96", "#191919", "#666666", "#e7e7e7"
NAMES = {"CredSweeper 1.21 (rules + ML)": "CredSweeper\nrules + ML", "CredSweeper 1.21 (rules only)": "CredSweeper\nrules only",
         "cbx": "cbx-secrets-detector\n(held-out repos)", "opf": "OpenAI\nPrivacy Filter", "detect-secrets": "detect-secrets",
         "Gitleaks 8.30": "Gitleaks", "Betterleaks": "Betterleaks"}
COL = "recall, passwords"


def main(root):
    t = pd.read_csv(os.path.join(root, "creddata_tools", "tools.csv"))
    t = t[t.scoring == "by value"][["tool", "tree", COL]]
    for k in ("cbx", "opf"):
        n = pd.read_csv(os.path.join(root, "creddata_neural", f"{k}.csv"))
        t = pd.concat([t, n.assign(tool=k)[["tool", "tree", COL]]])
    p = t.pivot(index="tool", columns="tree", values=COL)
    p = p.assign(drop=p.published - p.original).sort_values("drop")
    fig, ax = plt.subplots(figsize=(8.2, 4.9))
    for y, (tool, r) in enumerate(p.iterrows()):
        ax.plot([r.published, r.original], [y, y], color=GRID, lw=5, solid_capstyle="round", zorder=1)
        ax.scatter(r.published, y, s=95, color=LIGHT, edgecolor="white", lw=1.5, zorder=3, label="as published (scrambled)" if y == 0 else None)
        ax.scatter(r.original, y, s=95, color=DARK, edgecolor="white", lw=1.5, zorder=4, label="real values" if y == 0 else None)
        ax.scatter(r.faithful, y, s=60, marker="D", facecolor="none", edgecolor=INK, lw=1.3, zorder=5,
                   label="structure-preserving scramble (ours)" if y == 0 else None)
        if abs(r["drop"]) >= 0.1:
            ax.text(r.published + 0.022, y, f"{r.published:.0%}", va="center", fontsize=9, color=INK)
            ax.text(r.original - 0.022, y, f"{r.original:.0%}", va="center", ha="right", fontsize=9, color=INK)
        else:
            ax.text(max(r.published, r.original, r.faithful) + 0.03, y, f"{r.published:.0%} → {r.original:.0%}", va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(p)), [NAMES[i] for i in p.index], fontsize=9.5, color=INK)
    ax.set_xlim(-0.02, 1.08)
    ax.set_ylim(-0.6, len(p) - 0.4)
    ax.set_xticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"], color=MUTED)
    ax.set_xlabel("true passwords found", color=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    ax.legend(loc="lower center", bbox_to_anchor=(0.44, 1.0), ncol=3, frameon=False, fontsize=9, labelcolor=MUTED, handletextpad=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(root, "creddata_tools", "detectors.png"), dpi=170, facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1])
