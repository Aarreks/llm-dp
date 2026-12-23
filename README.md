# llm-dp

**A public benchmark for secret detectors makes them look far better at finding passwords than they are.**

[CredData](https://github.com/Samsung/CredData) replaces every real credential with random characters before release. Real passwords are words (`postgres`, `admin`). The published ones are gibberish, which is much easier to spot. We put the real values back and scored the same rows again:

![Password recall by detector](results/creddata_tools/detectors.png)

Read the [paper draft](paper/draft.md), or skim:

| Question | Answer | Evidence |
| --- | --- | --- |
| Who is affected? | Detectors that learn from data or measure randomness. Gitleaks and Betterleaks are not. | [scanners](results/creddata_tools/tools.md), [neural](results/creddata_neural) |
| Which secrets? | Guessable ones, mostly passwords (17% of the credentials). Random keys barely change. | [by kind of secret](results/mechanism/mechanism.md) |
| Does it hold elsewhere? | Yes. On a second benchmark with mostly random secrets, the same scramble inflates little except passwords. | [issue reports](results/issues/tools.md) |
| Is it just trivial passwords, one big repository or bad labels? | No. | [checks](results/creddata_tools/strata.md) |
| Does it change who wins? | On passwords, yes: CredSweeper falls behind Betterleaks. Over all credentials, no: CredSweeper still leads, F1 0.91 to 0.64. | [scanners](results/creddata_tools/tools.md) |
| Does it hurt training? | Yes. At equal false alarms, the same model finds 21% of real passwords when trained on published data and 64% when trained on real values. | [training](results/creddata_train/ettin-encoder-17m.md) |
| Can it be fixed? | Mostly. Swapping words for similar words closes 70% to 82% of the gap, and lifts the trained model from 21% to 53%. | [obfuscate.py](eval/obfuscate.py) |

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

## The scanner

The project began as `llmdp-scan`, which asks a 0.5B code model how many guesses it would need to write a string at its spot in the code. It needs no training data. On CredData's real values ([table](results/creddata_scorers/compare_real.md)):

| | F1 | ROC-AUC |
| --- | --- | --- |
| Token efficiency + word filter ([Rice, 2026](https://lookingatcomputer.substack.com/p/rare-not-random)) | 0.72 | 0.76 |
| llmdp-scan | 0.78 | 0.85 |

F1 is the same when its cutoffs are tuned on other repositories. It finds only 42% of real passwords. [Surprise Masking](https://arxiv.org/abs/2610.22988) (OpenAI, October 2026) proposed likelihood-based filtering first. Earlier attempts are in the [archive](archive).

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

## Open

- Tell the CredData maintainers (not done yet).
- Repeat on SecretBench, which has real values and more human-chosen secrets (access requested Nov 27, 2026).
