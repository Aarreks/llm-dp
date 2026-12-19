# llmdp-scan

A zero-shot secret scanner. It asks a small code LLM (Qwen2.5-0.5B) one question about each candidate string: **did the code before it predict it?** Dummy values, names echoed from the key, and strings repeated from above are predicted. Credentials are not, whether they are random keys or human-chosen passwords.

Score = −log10 P(value + closing quote | preceding 20 lines) per character, divided by the most a random character of the value's alphabet could cost. About 1.0 means "as unpredictable as random".

![CredData findings](results/creddata/findings.png)

## Findings on real code (CredData)

[Samsung CredData](https://github.com/Samsung/CredData): 9,000 labeled candidates sampled from 309 repos, 50% true. Mean over 10 splits with train and test repos disjoint; thresholds tuned on train. Full tables: [results/creddata/compare.md](results/creddata/compare.md).

| Method | Precision | Recall | F1 | FPR at 95% recall | ms per candidate |
| --- | --- | --- | --- | --- | --- |
| Gitleaks `generic-api-key` rule | 0.97 | 0.45 | 0.60 | n/a | 0.2 |
| Shannon entropy | 0.57 | 0.94 | 0.71 | 81% | <0.01 |
| [Token efficiency](https://lookingatcomputer.substack.com/p/rare-not-random) (Gitleaks author, 2026) | 0.72 | 0.91 | 0.79 | 53% | <0.01 |
| Token efficiency + word filter | 0.72 | 0.89 | 0.79 | 83% | 0.04 |
| LLM, no context | 0.80 | 0.95 | 0.87 | 32% | <8 |
| LLM, the value's own line | 0.85 | 0.95 | 0.90 | 18% | 8 |
| LLM, 20 lines of context | 0.90 | 0.97 | 0.93 | 10% | 20 |
| **llmdp-scan as shipped** (Stage 0 + LLM, fixed threshold) | **0.88** | **0.99** | **0.93** | **10%** | **20** |
| Logistic regression on LLM scores + cheap features | 0.96 | 0.97 | 0.97 | 4% | 20 |

1. **The LLM beats token efficiency, and context is why.** Each step of context cuts false positives: 32% → 18% → 10% at 95% recall, against 53% for token efficiency. The gap (F1 0.93 vs 0.79) is several times the split-to-split spread (±0.02 to ±0.05).

2. **CredData scrambles true passwords, and that flatters every randomness scorer.** CredData replaces each true credential character by character with a random one of the same class (lowercase → lowercase, digit → digit). The shape survives, and it shows the originals were not random: **69% of true passwords have human shapes** like `Aaaaa9999!` (1% would if they were random strings). They are published as gibberish such as `Jksxj5763!`, which is exactly what token efficiency and entropy reward.

3. **Restore those passwords and the randomness scorers miss almost all of them.** [eval/rehumanize.py](eval/rehumanize.py) rewrites the human-shaped true credentials (18% of all true credentials) as word-like strings with the same shape. Two variants bound the unknown originals: common English words (`hospital123`) and cliché passwords (`admin`, `princess123`). Thresholds stay as tuned on the published data.

   | Recall on human-shaped true passwords | As published | Common words | Cliché passwords |
   | --- | --- | --- | --- |
   | Token efficiency | 78% | 3% | 3% |
   | Token efficiency + word filter | 75% | 0% | 1% |
   | LLM + Nostril word filter (this repo's old default) | 90% | 3% | 11% |
   | Logistic regression trained on published CredData | 97% | 3% | 3% |
   | **llmdp-scan as shipped** | **99%** | **85%** | **65%** |

   Overall F1 for the shipped scanner goes 0.93 → 0.92 → 0.90; token efficiency goes 0.79 → 0.73 → 0.73. An arbitrary word in a password slot is still a surprise to the model; `password` or `changeme` there is not. Anything tuned or trained on CredData as published learns to demand randomness.

4. **What did not work.**
   - **Token DP** (summing over tokenizations, the original idea in [SPEC.md](SPEC.md)): no gain over the default tokenization at 77× the cost. A top-2 version is worse than both.
   - **Word filters** (Nostril): better precision on the published data, but they throw out human-chosen passwords before the LLM sees them. Now off by default (`--word-filter`).
   - **Value-blind slot typing** ([slot.py](llmdp_scan/slot.py)): scores whether a secret belongs at a position from how likely the model finds placeholders like `YOUR_API_KEY` there, without seeing the value. It works on hand-written cases, but is at chance on CredData (PR-AUC 0.53), because CredData's candidates all sit in credential-looking slots and its non-secrets are dummy values in those slots.
   - **Prompting the same model** "is this a secret?": near chance (synthetic set).

**Caveats.**
- True credentials in CredData are scrambled, so recall on published data is recall on random strings. The restored-password numbers are a stress test built here, not a measurement of real passwords.
- 39% of non-secret values already appear in their own 20 lines of context; true credentials never do, because each occurrence is scrambled separately. Without those rows the LLM still leads (AUC 0.92 vs 0.87). In the scanner, the first occurrence of a value in a file decides for its repeats.
- Evaluated on a 9,000-candidate random sample of the 26,949 the converter keeps. 4 of 337 repos fail to check out on Windows.

## How a candidate is decided ([router.py](llmdp_scan/router.py))

1. **Stage 0** ([stage0.py](llmdp_scan/stage0.py)): known provider formats (`AKIA…`, `ghp_…`, `sk_live_…`) flag; placeholders (`changeme`, `${API_KEY}`, `xxxx…`) skip.
2. **LLM**: prompt = up to 20 lines of code through the opening quote; target = value + closing delimiter. Flag at score ≥ 0.65.

## Quickstart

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
# CredData: clone https://github.com/Samsung/CredData, run its download_data.py, then:
python eval/creddata.py path/to/CredData data/creddata.csv
python eval/compare.py data/creddata.csv results/creddata --limit 9000          # ~25 min on an RTX 4060
python eval/rehumanize.py data/creddata.csv results/creddata results/creddata_rehumanized common
python eval/compare.py results/creddata_rehumanized/data.csv results/creddata_rehumanized \
    --tune-on results/creddata data/creddata.csv                                # same for `cliche`
python eval/figure.py results

# Synthetic smoke set (fresh fake keys, so nothing can be memorized)
python eval/make_synthetic.py data/synthetic.csv
python eval/run_eval.py data/synthetic.csv results/synthetic                    # token DP + baselines, ~45 min
python eval/pareto.py data/synthetic.csv results/synthetic
```

## Layout

```
llmdp_scan/   router.py (decision path)  dp.py (LLM scoring, token DP)  stage0.py  extract.py  slot.py  cli.py
eval/         creddata.py  compare.py  rehumanize.py  figure.py  scorers.py (baselines)
              make_synthetic.py  run_eval.py  pareto.py  secretbench.py (untested converter)
results/      creddata*/ (real code)  synthetic/ (smoke set)
SPEC.md       the original plan and hypotheses
```

## Synthetic smoke set

540 generated candidates, used to build the pipeline. [pareto.md](results/synthetic/pareto.md), [pareto.png](results/synthetic/pareto.png).

| Method | FPR at 95% recall | ms per candidate |
| --- | --- | --- |
| Shannon entropy | 59% | <0.01 |
| Nostril | 33% | 0.03 |
| LLM, default tokenization (Qwen2.5-1.5B) | 28% | 32 |
| LLM token DP | 27% | 2300 |
| llmdp-scan as shipped | 14% | 3 |
| llmdp-scan `--word-filter` | 8% | 3 |

Its secrets are random by construction and its contexts are templated, which is why the word filter looked better here and context looked useless. CredData reversed both.

## Next steps

1. **Unscrambled secrets.** SecretBench has real values (access requested Nov 27, 2026). It settles the restored-password numbers and allows the memorization check: do leaked keys cost less than fresh ones?
2. **Speed.** 20 ms per candidate is 20 lines of context. Candidates in one file share most of it, so compute the prefix once and reuse its KV cache.
3. **Slot typing where it should matter**: candidates outside keyword-selected lines, and random IDs versus keys. CredData cannot test either.
4. **Closest prior work**: [token efficiency](https://lookingatcomputer.substack.com/p/rare-not-random) (tokenizer only, no context), [Secretron](https://arxiv.org/abs/2608.04523) (supervised on SecretBench, 98% F1), detect-secrets' gibberish filter and Nostril (character models).
