"""What true credentials look like under each way of writing them.

    python eval/characterize.py results/creddata_variants published=data/creddata.csv original=/private/original.csv ...
"""
import os
import sys

import numpy as np
import pandas as pd
from zxcvbn import zxcvbn

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.scorers import is_human_shaped, token_eff_cl100k, word_like  # noqa: E402
from llmdp_scan.features import entropy  # noqa: E402


def guesses(s):
    return zxcvbn(s[:64])["guesses_log10"]


def main(out, *specs):
    frames = {k: pd.read_csv(v, keep_default_na=False) for k, v in (s.split("=", 1) for s in specs)}
    ids = set.intersection(*[set(d.id) for d in frames.values()])
    rows = []
    for name, d in frames.items():
        d = d[d.id.isin(ids) & (d.label == 1) & d.candidate.str.len().between(1, 300)]
        cat = d.category.str.split(":").str[0]
        for group, g in [("all true credentials", d), ("passwords", d[cat == "Password"]), ("keys", d[cat == "Key"])]:
            v = g.candidate.tolist()
            z = np.array([guesses(s) for s in v])
            rows.append({"written as": name, "group": group, "n": len(g),
                         "word-like (Nostril)": np.mean([word_like(s) for s in v]),
                         "human-shaped": np.mean([is_human_shaped(s) for s in v]),
                         "tokens per char, median": np.median([token_eff_cl100k("", s, "") for s in v]),
                         "entropy bits/char, median": np.median([entropy(s) for s in v]),
                         "zxcvbn log10 guesses, median": np.median(z),
                         "guessable in < 1e6 (zxcvbn)": (z < 6).mean(),
                         "already in its 20-line context": np.mean([s in p[-1500:] for s, p in zip(v, g.prefix)])})
    r = pd.DataFrame(rows)
    os.makedirs(out, exist_ok=True)
    r.to_csv(os.path.join(out, "characterize.csv"), index=False)
    md = "\n\n".join(f"## {grp}\n\n" + g.drop(columns="group").to_markdown(index=False, floatfmt=".2f")
                     for grp, g in r.groupby("group", sort=False))
    open(os.path.join(out, "characterize.md"), "w", encoding="utf-8").write(md + "\n")
    print(md)


if __name__ == "__main__":
    main(*sys.argv[1:])
