# llm-dp

An audit of the benchmark behind today's secret scanners, and a small LLM-based scanner built along the way.

## The finding

[CredData](https://github.com/Samsung/CredData) is a public benchmark for finding credentials in code. To avoid spreading real credentials, it replaces each one with random characters. That makes them easier to find: real passwords are words (`postgres`, `admin`), the published ones are gibberish, and "looks random" becomes the answer key.

We put the original values back, from the source commits CredData itself downloads, and scored the same rows again:

![Password recall by detector](results/creddata_tools/detectors.png)

- **Learned and randomness-based detectors drop sharply on passwords.** Gitleaks and Betterleaks, which rely on patterns, do not; CredSweeper's rules without its ML filter drop from 99% to 80%.
- **The password ranking changes, the overall one does not.** CredSweeper leads Betterleaks 98% to 64% on the benchmark and trails it 44% to 70% on real passwords. Over all labeled rows with real values it still leads (F1 0.905 to 0.642) and flags fewer non-secrets (0.8% to 7.5%), on rows that come from its own rules.
- **It is not just trivial passwords**, one large repository, or bad labels ([checks](results/creddata_tools/strata.md)).
- **There are two causes.** Real words become random strings, which flatters anything that looks at the value. Copies of one value stop matching, which flatters models that read context ([breakdown](results/creddata_variants/variants.md)).
- **It also mis-trains detectors.** The same model finds 21% of real passwords when trained on the published data and 64% when trained on real values, at equal false alarms ([training](results/creddata_train/ettin-encoder-17m.md)).
- **It is fixable.** Swapping words for similar words, and using one replacement per value, closes 70% to 82% of the detectors' gap and raises the trained model from 21% to 53% ([obfuscate.py](eval/obfuscate.py)).

**Paper draft: [paper/draft.md](paper/draft.md).** Tables: [scanners](results/creddata_tools/tools.md), [neural detectors](results/creddata_neural), [string and LLM scorers](results/creddata_variants/variants.md), [what real credentials look like](results/creddata_variants/characterize.md).

## The scanner

`llmdp-scan` asks a 0.5B code model how many guesses it would need to write a string at its spot in the code. It needs no training data. On CredData's real values ([table](results/creddata_original_first/compare.md)):

| | F1 | ROC-AUC |
| --- | --- | --- |
| Token efficiency + word filter ([Rice, 2026](https://lookingatcomputer.substack.com/p/rare-not-random)) | 0.72 | 0.76 |
| llmdp-scan | 0.78 | 0.85 |

It ranks candidates better than string-only scores (ROC-AUC gap +0.11, 95% interval +0.04 to +0.16), but finds only 42% of real passwords. [Surprise Masking](https://arxiv.org/abs/2610.22988) (OpenAI, October 2026) proposed likelihood-based filtering first.

What did not help: summing over tokenizations (the original idea in [SPEC.md](SPEC.md)), word filters, judging the position without the value ([slot.py](llmdp_scan/slot.py)), and asking the model "is this a secret?".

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

## Reproduce

```sh
# 1. Clone CredData, run its download_data.py, keep its tmp/ folder. Then build the four versions.
#    Everything under /private holds real credentials that are public on GitHub: keep it out of any
#    repository, never test whether a value works, publish aggregate numbers only.
python eval/creddata_trees.py path/to/CredData /private/trees
V="published=path/to/CredData/data consistent=/private/trees/consistent faithful=/private/trees/faithful original=/private/trees/original"

# 2. Off-the-shelf scanners (needs gitleaks, betterleaks, detect-secrets, credsweeper)
python eval/tools.py path/to/CredData /private/reports $V --table results/creddata_tools
python eval/strata.py path/to/CredData /private/reports results/creddata_tools $V

# 3. Neural detectors and the training experiment
python eval/windows.py path/to/CredData /private/windows.pkl $V
python eval/neural.py cbx path/to/cbx-secrets-detector-17M /private/windows.pkl results/creddata_neural --root path/to/CredData
python eval/neural.py opf path/to/privacy-filter /private/windows.pkl results/creddata_neural --n 5000
python eval/train.py /private/windows.pkl results/creddata_train /private/preds
python eval/figure_detectors.py results

# 4. String and LLM scorers: candidate CSVs, then scores, then the comparison across versions
python eval/creddata.py path/to/CredData data/creddata.csv
python eval/creddata.py path/to/CredData /private/original.csv --tree /private/trees/original --ids-from data/creddata.csv   # add --first for first occurrences
python eval/compare.py /private/original.csv results/creddata_original
python eval/variants.py results/creddata_variants published=data/creddata.csv:results/creddata original=/private/original.csv:results/creddata_original
```

## Layout

```
paper/        draft
eval/         creddata_trees.py + obfuscate.py (the four versions)  tools.py  strata.py  neural.py  train.py
              compare.py  variants.py  characterize.py (string and LLM scorers)  make_synthetic.py  run_eval.py  pareto.py
llmdp_scan/   router.py (decision)  dp.py (LLM scoring)  stage0.py  extract.py  cli.py
results/      one folder per experiment
```

## Open

- Tell the CredData maintainers (not done yet).
- Repeat on SecretBench, which has unscrambled values (access requested Nov 27, 2026).
