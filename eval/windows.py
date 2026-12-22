"""Text windows around labeled values, identical rows in every tree. Input for eval/neural.py and eval/train.py.

    python eval/windows.py path/to/CredData /private/windows.pkl published=path/to/CredData/data original=/private/trees/original ...

Each window is the value's line with up to BEFORE / AFTER characters around the value. Holds real credentials
for the `original` tree: keep the output private.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.tools import labels, read_lines  # noqa: E402

BEFORE, AFTER, LINES, MAX_LEN = 900, 400, 15, 300


def cut(rows, tree):
    out = {}
    for path, g in rows.groupby("path", sort=False):
        lines = read_lines(os.path.join(tree, path))
        for i, a, (s, e) in zip(g.index, g.a, g.span):
            if a > len(lines) or e > len(lines[a - 1]):
                continue
            line = lines[a - 1]
            pre = ("\n".join(lines[max(0, a - 1 - LINES): a - 1] + [line[:s]]))[-BEFORE:]
            post = ("\n".join([line[e:]] + lines[a: a + LINES]))[:AFTER]
            out[i] = (pre, line[s:e], post)
    return out


def main(root, dest, *specs):
    trees = dict(s.split("=", 1) for s in specs)
    rows = labels(root)
    rows = rows[(rows.a == rows.b) & rows.span.map(lambda x: 0 <= x[0] < x[1] and x[1] - x[0] <= MAX_LEN)]
    with ProcessPoolExecutor(len(trees)) as pool:
        got = dict(zip(trees, pool.map(cut, [rows] * len(trees), trees.values())))
    keep = set.intersection(*[set(g) for g in got.values()])
    # non-secrets must read the same everywhere; drop exact repeats (same value and same line start as published)
    ref = got["published"]
    seen, idx = set(), []
    for i in rows.index:
        if i not in keep or (not rows.true[i] and len({g[i][1] for g in got.values()}) > 1):
            continue
        key = (ref[i][1], ref[i][0].rsplit("\n", 1)[-1])
        if key not in seen:
            seen.add(key)
            idx.append(i)
    d = rows.loc[idx, ["id", "repo", "path", "true", "cat"]].copy()
    for t, g in got.items():
        d[t] = [g[i] for i in idx]
    d.to_pickle(dest)
    print(f"{len(d)} rows, {d.true.mean():.1%} true, {d.repo.nunique()} repos")


if __name__ == "__main__":
    main(*sys.argv[1:])
