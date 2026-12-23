"""Fail if any staged text file contains a real credential value from the private data. Run before every push."""
import os
import subprocess
import sys

import pandas as pd

P = os.path.expanduser(os.environ.get("CREDDATA_PRIVATE", "~/creddata-private"))


def main():
    path = os.path.join(P, "windows.pkl")
    if not os.path.exists(path):
        return print("no private data on this machine, nothing to check")
    d = pd.read_pickle(path)
    values = {row[1] for row, true in zip(d.original, d.true) if true and len(row[1]) >= 10}
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, check=True).stdout
    names = [n for n in git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR").decode().split("\0") if n]
    bad = [n for n in names if (t := git("show", f":{n}").decode(errors="replace")) and any(v in t for v in values)]
    print(f"{len(names)} staged files checked against {len(values)} real values")
    if bad:
        sys.exit(f"REAL CREDENTIAL VALUES in: {', '.join(bad)}")


if __name__ == "__main__":
    main()
