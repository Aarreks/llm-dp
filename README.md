# llm-dp

An audit of the benchmark behind today's secret scanners, and a small LLM-based scanner built along the way.

## The finding

[CredData](https://github.com/Samsung/CredData) is a public benchmark for finding credentials in code. To avoid spreading real credentials, it replaces each one with random characters. That makes them easier to find: real passwords are words (`postgres`, `admin`), the published ones are gibberish, and "looks random" becomes the answer key.

We put the original values back, from the source commits CredData itself downloads, and scored the same rows again:

![Password recall by detector](results/creddata_tools/detectors.png)

- **Detectors that learn from data or measure randomness drop sharply on real passwords.** Gitleaks and Betterleaks do not. CredSweeper goes from well ahead of Betterleaks (98% to 64%) to behind it (44% to 70%).
- **This is about passwords, 17% of the true credentials.** Over all credentials CredSweeper still wins easily on real values (F1 0.91 to 0.64), with far fewer false alarms (0.8% to 7.5% of non-secrets).
- **It only affects secrets people choose or reuse.** On a [second benchmark](results/issues/tools.md) whose secrets are mostly random keys, the same scramble inflates nothing except passwords. Secret by secret, the change comes almost entirely from guessable values ([mechanism](results/mechanism/mechanism.md)).
- **It is not just trivial passwords**, one large repository, or bad labels ([checks](results/creddata_tools/strata.md)).
- **There are two causes.** Real words become random strings, which flatters anything that looks at the value. Copies of one value stop matching, which flatters models that read context ([breakdown](results/creddata_scorers/variants.md)).
- **It also mis-trains detectors.** The same model finds 21% of real passwords when trained on the published data and 64% when trained on real values, at equal false alarms ([training](results/creddata_train/ettin-encoder-17m.md)).
- **It is fixable.** Swapping words for similar words, and using one replacement per value, closes 70% to 82% of the detectors' gap and raises the trained model from 21% to 53% ([obfuscate.py](eval/obfuscate.py)).

**Paper draft: [paper/draft.md](paper/draft.md).** Tables: [scanners](results/creddata_tools/tools.md), [neural detectors](results/creddata_neural), [string and LLM scorers](results/creddata_scorers/variants.md), [what real credentials look like](results/creddata_scorers/characterize.md).

## The scanner

`llmdp-scan` asks a 0.5B code model how many guesses it would need to write a string at its spot in the code. It needs no training data. On CredData's real values ([table](results/creddata_scorers/compare_real.md)):

| | F1 | ROC-AUC |
| --- | --- | --- |
| Token efficiency + word filter ([Rice, 2026](https://lookingatcomputer.substack.com/p/rare-not-random)) | 0.72 | 0.76 |
| llmdp-scan | 0.78 | 0.85 |

With cutoffs tuned on other repositories instead, F1 stays the same (0.80 for both on the same splits). It ranks candidates better than string-only scores (ROC-AUC gap +0.11, 95% interval +0.04 to +0.16), but finds only 42% of real passwords. [Surprise Masking](https://arxiv.org/abs/2610.22988) (OpenAI, October 2026) proposed likelihood-based filtering first.

What did not help: summing over tokenizations ([the original idea](archive)), word filters, judging the position without looking at the value, and asking the model "is this a secret?".

### How it decides ([router.py](llmdp_scan/router.py))

1. **Stage 0** ([stage0.py](llmdp_scan/stage0.py)): known provider formats (`AKIA…`, `ghp_…`, `sk_live_…`) flag; placeholders (`changeme`, `${API_KEY}`, `xxxx…`) skip.
2. **LLM**, at the value's first occurrence in the file: prompt = up to 20 lines of code through the opening quote; target = value + closing delimiter.
   - *guesses* = −log10 P(target | prompt).
   - *randomness* = that cost per character, as a fraction of what a random string of the same alphabet costs.
3. Flag when guesses ≥ 8 (10^8 tries) **and** randomness ≥ 0.5. Guesses alone flag long ordinary identifiers; randomness alone ranks short strings badly.

About 18 ms per candidate with 20 lines of context on an RTX 4060 laptop.

### Use it

```sh
pip install -e ".[eval]"        # needs torch; a GPU helps. Downloads Qwen/Qwen2.5-0.5B (~1 GB)
llmdp-scan path/to/repo         # prints path:line reason score; exit 1 if anything is flagged
llmdp-scan --staged             # only lines added in the git index
pytest tests                    # fast, no model download
```

Pre-commit (`.pre-commit-config.yaml` in the target repo):

```yaml
- repo: https://github.com/Aarreks/llm-dp
  rev: main
  hooks: [{id: llmdp-scan}]
```

## Work on it

```sh
git clone https://github.com/Aarreks/llm-dp && cd llm-dp
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[eval]"
pytest tests
```

That is enough to edit the paper and read the results, which are all in `results/`. With Claude Code, run `claude` in this folder: [CLAUDE.md](CLAUDE.md) has the rules and the open tasks.

To run new experiments, build the data once with `python reproduce.py setup`. `python reproduce.py` lists the other steps and what each needs (some need an NVIDIA GPU). Scanners are separate installs: [Gitleaks](https://github.com/gitleaks/gitleaks), [Betterleaks](https://github.com/betterleaks/betterleaks), and `pip install credsweeper`; missing ones are skipped.

**The data holds real credentials** that are public on GitHub. It stays in `~/creddata-private`, outside the repository. Never commit it or test whether a credential works. Run `python eval/check_private.py` before each push.

## Layout

```
paper/        draft
reproduce.py  runs every experiment
eval/         creddata_trees.py + obfuscate.py (the four versions)  tools.py  strata.py  neural.py  train.py
              compare.py  variants.py  characterize.py (string and LLM scorers)
llmdp_scan/   router.py (decision)  dp.py (LLM scoring)  stage0.py  extract.py  cli.py
results/      one folder per experiment
archive/      the original scanner project, not maintained
```

## Open

- Tell the CredData maintainers (not done yet).
- Repeat on SecretBench, which has real values and more human-chosen secrets (access requested Nov 27, 2026).
