"""Run off-the-shelf secret scanners on a CredData file tree and score them against CredData's labels.

    python eval/tools.py path/to/CredData /private/reports published=path/to/CredData/data original=/private/trees/original ...
        ... --table results/creddata_tools      # also score; finished tool runs are reused

Scoring is per labeled row. "By line": the tool reported something on the row's line(s). "By value": it did so
for any row in the same file with the same value, so tools that report a repeated secret once lose nothing.
No tool here contacts a service: Betterleaks' --validation stays off and TruffleHog is left out because it
verifies by default.
"""
import csv
import glob
import json
import os
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd



def find(binary):
    """On PATH, or where `go install` puts it."""
    path = shutil.which(binary) or shutil.which(binary, path=os.path.join(os.path.expanduser("~"), "go", "bin"))
    if not path:
        raise FileNotFoundError(f"{binary} is not installed")
    return path


def _leaks(binary):
    def run(tree, report):
        subprocess.run([find(binary), "dir", ".", "-f", "json", "-r", report, "--exit-code", "0",
                        "--no-banner", "--redact", "-l", "error"], cwd=tree, check=True, capture_output=True)
        return [(f["File"].replace("\\", "/").lstrip("./"), f["StartLine"], f["EndLine"], f["RuleID"])
                for f in json.load(open(report, encoding="utf-8"))]
    return run


def detect_secrets(tree, report):
    out = subprocess.run([sys.executable, "-m", "detect_secrets", "scan", "--all-files", "."], cwd=tree, check=True,
                         capture_output=True, text=True, encoding="utf-8").stdout
    open(report, "w", encoding="utf-8").write(out)
    return [(path.replace("\\", "/"), s["line_number"], s["line_number"], s["type"])
            for path, found in json.loads(out)["results"].items() for s in found]


def _credsweeper(*extra):
    def run(tree, report):
        subprocess.run([sys.executable, "-m", "credsweeper", "--path", ".", "--save-json", report, "--no-stdout", "--hashed",
                        "--jobs", "8", "--log", "error", *extra], cwd=tree, check=True, capture_output=True)
        return [(ld["path"].replace("\\", "/").lstrip("./"), ld["line_num"], ld["line_num"], c["rule"])
                for c in json.load(open(report, encoding="utf-8")) for ld in c["line_data_list"]]
    return run


TOOLS = {"Gitleaks 8.30": _leaks("gitleaks"), "Betterleaks": _leaks("betterleaks"),
         "detect-secrets": detect_secrets, "CredSweeper 1.21 (rules + ML)": _credsweeper(),
         "CredSweeper 1.21 (rules only)": _credsweeper("--ml_threshold", "0")}


def labels(root):
    rows = []
    for m in glob.glob(os.path.join(root, "meta", "*.csv")):
        for r in csv.DictReader(open(m, encoding="utf-8")):
            span = (int(r["ValueStart"]), int(r["ValueEnd"])) if r["ValueStart"] and r["ValueEnd"] else (-1, -1)
            rows.append({"id": r["Id"], "repo": r["RepoName"], "path": r["FilePath"].split("/", 1)[1],
                         "a": int(r["LineStart"]), "b": int(r["LineEnd"]), "span": span,
                         "true": r["GroundTruth"] == "T", "cat": r["Category"].split(":")[0]})
    return pd.DataFrame(rows)


def read_lines(path):
    try:
        text = open(path, encoding="utf-8", errors="replace", newline="").read()
    except OSError:
        return []
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def values(rows, tree):
    """The labeled value of every single-line row, as written in this tree (None when there is no span)."""
    out = pd.Series([None] * len(rows), index=rows.index, dtype=object)
    for path, g in rows.groupby("path", sort=False):   # one file at a time: the tree does not fit in memory
        lines = read_lines(os.path.join(tree, path))
        for i, a, b, (s, e) in zip(g.index, g.a, g.b, g.span):
            if a == b and 0 <= s < e and a <= len(lines) and e <= len(lines[a - 1]):
                out[i] = lines[a - 1][s:e]
    return out.tolist()


def flags(rows, findings, vals):
    """(flagged by line, flagged by value). By value, reporting one copy of a value in a file counts for every
    row in that file with the same value: tools that report each secret once per file are not penalized."""
    hit = defaultdict(set)
    for path, a, b, _ in findings:
        hit[path].update(range(a, b + 1))
    line = np.array([any(k in hit[p] for k in range(a, b + 1)) for p, a, b in zip(rows.path, rows.a, rows.b)])
    found = {(p, v) for p, v, f in zip(rows.path, vals, line) if f and v is not None}
    value = np.array([f or (v is not None and (p, v) in found) for p, v, f in zip(rows.path, vals, line)])
    return line, value


def prf(y, f):
    tp, fp = (y & f).sum(), (~y & f).sum()
    p, r = tp / max(1, tp + fp), tp / max(1, y.sum())
    return p, r, 2 * p * r / max(1e-9, p + r)


def bootstrap(rows, y, f_ref, f, mask, n=1000):
    """95% interval for recall(f) - recall(f_ref) on the masked true rows, resampling whole repositories."""
    g = pd.DataFrame({"repo": rows.repo[mask], "d": f[mask].astype(float) - f_ref[mask]}).groupby("repo").d.agg(["sum", "size"])
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(g), (n, len(g)))
    d = g["sum"].to_numpy()[idx].sum(1) / g["size"].to_numpy()[idx].sum(1)
    return np.quantile(d, [0.025, 0.975])


def main(root, reports, *args):
    os.makedirs(reports, exist_ok=True)
    table_dir = args[args.index("--table") + 1] if "--table" in args else None
    for spec in [a for a in args if "=" in a]:
        name, tree = spec.split("=", 1)
        for tool, run in TOOLS.items():
            norm = os.path.join(reports, f"{tool.split()[0].lower()}{'_rules' if 'only' in tool else ''}__{name}.findings.json")
            if os.path.exists(norm):
                continue
            t = time.perf_counter()
            try:
                found = run(os.path.abspath(tree), os.path.abspath(norm.replace(".findings.json", ".raw.json")))
            except FileNotFoundError as e:
                print(f"{tool} skipped: {e}", flush=True)
                continue
            except subprocess.CalledProcessError as e:
                print(f"{tool} on {name} FAILED: {(e.stderr or b'')[-400:]}", flush=True)
                continue
            json.dump({"tool": tool, "tree": name, "seconds": time.perf_counter() - t, "findings": found},
                      open(norm, "w", encoding="utf-8"))
            print(f"{tool} on {name}: {len(found)} findings, {time.perf_counter() - t:.0f}s", flush=True)
    if table_dir:
        os.makedirs(table_dir, exist_ok=True)
        table(root, reports, table_dir, dict(a.split("=", 1) for a in args if "=" in a))


def table(root, reports, out_dir, trees):
    rows = labels(root)
    y = rows.true.to_numpy()
    pw = y & (rows.cat == "Password").to_numpy()
    with ProcessPoolExecutor(len(trees)) as pool:
        vals = dict(zip(trees, pool.map(values, [rows] * len(trees), trees.values())))
    out, by_value = [], {}
    for f in sorted(glob.glob(os.path.join(reports, "*.findings.json"))):
        d = json.load(open(f, encoding="utf-8"))
        if d["tree"] not in trees:
            continue
        line, value = flags(rows, d["findings"], vals[d["tree"]])
        by_value[(d["tool"], d["tree"])] = value
        for how, fl in (("by value", value), ("by line", line)):
            p, r, f1 = prf(y, fl)
            out.append({"scoring": how, "tool": d["tool"], "tree": d["tree"], "precision": p, "recall": r, "F1": f1,
                        "recall, passwords": fl[pw].mean(), "recall, other": fl[y & ~pw].mean(),
                        "flagged non-secrets": fl[~y].mean()})
    df = pd.DataFrame(out)
    df["tree"] = pd.Categorical(df.tree, list(trees))
    df = df.sort_values(["scoring", "tool", "tree"], ascending=[False, True, True])
    df.to_csv(os.path.join(out_dir, "tools.csv"), index=False)
    gaps = []
    for tool in sorted({t for t, _ in by_value}):
        for t in trees:
            if t != "original" and (tool, t) in by_value and (tool, "original") in by_value:
                for name, mask in (("all true", y), ("passwords", pw)):
                    a, b = by_value[(tool, t)], by_value[(tool, "original")]
                    lo, hi = bootstrap(rows, y, a, b, mask)
                    gaps.append({"tool": tool, "from": t, "rows": name, "recall there": a[mask].mean(),
                                 "recall on original": b[mask].mean(), "change": b[mask].mean() - a[mask].mean(),
                                 "95% low": lo, "95% high": hi})
    gaps = pd.DataFrame(gaps)
    gaps.to_csv(os.path.join(out_dir, "gaps.csv"), index=False)
    with open(os.path.join(out_dir, "tools.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# Off-the-shelf scanners on four versions of the same {len(rows)} labeled rows ({y.sum()} true)\n\n")
        for how, g in df.groupby("scoring", sort=False):
            fh.write(f"## Scored {how}\n\n{g.drop(columns='scoring').to_markdown(index=False, floatfmt='.3f')}\n\n")
        fh.write("## Change in recall when true credentials get their original values back\n\nScored by value; "
                 "intervals resample whole repositories.\n\n" + gaps.to_markdown(index=False, floatfmt=".3f") + "\n")
    print(open(os.path.join(out_dir, "tools.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main(*sys.argv[1:])
