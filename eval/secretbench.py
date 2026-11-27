"""Convert a SecretBench export into the eval CSV format (id, repo, category, label, candidate, prefix, closing).

Needs (after access is granted, see README):
  1. the `secrets` table exported to CSV:
       bq extract --destination_format CSV dev-range-332204:secretbench.secrets gs://<your-bucket>/secrets.csv
     (or run `SELECT * FROM dev-range-332204.secretbench.secrets` in the console and save as CSV)
  2. Files.zip from gs://secretbench, unzipped.

    python eval/secretbench.py secrets.csv Files/ data/secretbench.csv

ASSUMPTION to check on first run: each file in Files/ is named by its `file_identifier`
(any extension). Rows whose file cannot be found are counted and dropped.
"""
import csv
import sys
from pathlib import Path

CONTEXT_LINES = 20
QUOTES = "\"'`"


def main(table, files_dir, out):
    index = {p.stem: p for p in Path(files_dir).rglob("*") if p.is_file()}
    kept = missing = 0
    with open(table, newline="", encoding="utf-8") as fin, open(out, "w", newline="", encoding="utf-8") as fout:
        w = csv.DictWriter(fout, fieldnames=["id", "repo", "category", "label", "candidate", "prefix", "closing"])
        w.writeheader()
        for r in csv.DictReader(fin):
            p = index.get(r["file_identifier"])
            if p is None or r["is_multiline"].lower() == "true":  # multi-line keys go to Stage 0 by format
                missing += p is None
                continue
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
            secret = r["secret"].removeprefix("[").removesuffix("]")
            i = int(r["start_line"]) - 1
            if i >= len(lines):
                missing += 1
                continue
            line = lines[i]
            col = line.find(secret)  # start_column conventions vary; locate the string itself
            if col < 0:
                missing += 1
                continue
            after = line[col + len(secret): col + len(secret) + 1]
            w.writerow({
                "id": r["id"], "repo": r["repo_identifier"], "category": r["category"],
                "label": int(r["label"].lower() == "true"), "candidate": secret,
                "prefix": "".join(lines[max(0, i - CONTEXT_LINES): i]) + line[:col],
                "closing": after if after in QUOTES else ("\n" if not after.strip() else ""),
            })
            kept += 1
    print(f"kept {kept}, dropped {missing} (file or string not found)")


if __name__ == "__main__":
    main(*sys.argv[1:4])
