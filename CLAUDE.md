# Working in this repo

An audit of CredData, a public benchmark for secret detectors, plus a small LLM-based scanner. Read `README.md`, then `paper/draft.md`. The paper is the main output. `SPEC.md` is the superseded original plan.

## Rules

- **Real credentials.** The private folder (`~/creddata-private` or `$CREDDATA_PRIVATE`) holds real credentials that are public on GitHub. Never commit them, print them, paste them into a prompt or a log, or test whether one works. Publish totals only.
- **Before each push,** run `python eval/check_private.py`. It fails if a staged file contains a real value.
- **Do not run TruffleHog, or Betterleaks with `--validation`.** They try credentials against live services.
- **Do not contact the CredData maintainers or post about the findings** without asking Alex.
- Keep it small: no new docs or scripts when an existing one can be extended. Short, plain writing.

## Commands

```sh
pip install -e ".[eval]"         # GPU steps also need a CUDA build of PyTorch
pytest tests
python reproduce.py              # lists the steps; `setup` first, can take an hour on Windows
```

`results/` is committed, so writing and analysis need no setup. Only new experiments need the private data.

## Lessons

- One repository is 24% of CredData. Cap rows per repository, split by repository, and resample repositories for intervals.
- Compare detectors at the same false-alarm rate, not only at their default thresholds.
- Never judge a detector or tune a threshold on published CredData alone.
- One GPU job at a time on an 8 GB card.

## Open work, most useful first

1. A second benchmark with unscrambled values. SecretBench access was requested Nov 27, 2026; each person signs their own data agreement.
2. Repeat `eval/train.py` with a larger encoder: `--model microsoft/codebert-base`.
3. Turn `paper/draft.md` into a submission: figures, a proper related-work section, a venue.
