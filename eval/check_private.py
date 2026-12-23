"""Fail if the staged changes add a real credential value from the private data. Run before every push."""
import os
import subprocess
import sys

import pandas as pd

P = os.path.expanduser(os.environ.get("CREDDATA_PRIVATE", "~/creddata-private"))


def main():
    values = set()
    for path in ("windows.pkl", os.path.join("issues", "windows.pkl")):
        if os.path.exists(os.path.join(P, path)):
            d = pd.read_pickle(os.path.join(P, path))
            values |= {row[1] for row, true in zip(d.original, d.true) if true and len(row[1]) >= 10 and not set(row[1]) & set("()[]{}")}   # brackets: code fragments labeled as secrets
    if not values:
        return print("no private data on this machine, nothing to check")
    diff = subprocess.run(["git", "diff", "--cached", "-U0", "--no-color"], capture_output=True, check=True).stdout
    bad, name = set(), ""
    for line in diff.decode(errors="replace").splitlines():
        if line.startswith("+++ "):
            name = line[6:]
        elif line.startswith("+") and any(v in line for v in values):
            bad.add(name)
    if bad:
        sys.exit(f"REAL CREDENTIAL VALUES in: {', '.join(sorted(bad))}")
    print(f"staged changes contain none of the {len(values)} real values")


if __name__ == "__main__":
    main()
