# Working in this repo

An audit of CredData, a public benchmark for secret detectors. Main output: `paper/draft.md`. Read `README.md`, then the draft.

## Rules

- **Real credentials.** The private folder (`~/creddata-private` or `$CREDDATA_PRIVATE`) holds real credentials that are public on GitHub. Never commit, print or paste them, and never test whether one works. Publish totals only.
- **Before each push,** run `python eval/check_private.py`.
- **Do not run TruffleHog, or Betterleaks with `--validation`.** They try credentials against live services.
- **Ask Alex before any public post:** issues or messages to the CredData maintainers, comments, social media.
- **Every number in the README and the draft must come from a file in `results/`.** Change the script, rerun it, then the text.
- Keep it small. Extend a script before adding one. Short, plain writing.

## Where things are

| To change | Edit | Output |
| --- | --- | --- |
| How the versions of the data are built | `eval/creddata_trees.py`, `eval/obfuscate.py` (our scramble) | private folder |
| The second benchmark | `eval/issues.py` | `results/issues/` |
| Scanner results, robustness checks | `eval/tools.py`, `eval/strata.py` | `results/creddata_tools/` |
| OpenAI and cbx results | `eval/neural.py` | `results/creddata_neural/` |
| Training experiment | `eval/train.py` | `results/creddata_train/` |
| Which secrets cause the change | `eval/mechanism.py` | `results/mechanism/` |
| Token efficiency, entropy, LLM scores | `eval/scorers.py`, `compare.py`, `variants.py` | `results/creddata_scorers/` |
| Main figure | `eval/figure_detectors.py` | `results/creddata_tools/detectors.png` |
| The scanner itself | `llmdp_scan/router.py` | |

`python reproduce.py` lists the steps that run all of this and what each needs. `archive/` is the old project; leave it alone.

Names used in the code: **published** = CredData's scramble; **consistent** = same scramble for every copy of a value; **faithful** = our structure-preserving scramble; **original** = the real values.

## Lessons

- One repository is 24% of CredData. Cap rows per repository, split by repository, and resample repositories for intervals.
- Compare detectors at the same false-alarm rate, not only at their default thresholds.
- Never judge a detector or tune a threshold on published CredData alone.
- One GPU job at a time on an 8 GB card. Read data files one at a time: CredData does not fit in memory.

## Open work

1. SecretBench, once access is granted (requested Nov 27, 2026; each person signs their own agreement).
2. Turn the draft into a submission: venue, format, fuller related work.
3. After the maintainers have been told: offer them `eval/obfuscate.py` as a fix.
