# llmdp-scan

A zero-shot secret scanner, and an audit of the benchmark used to evaluate such scanners.

The scanner asks a small code LLM (Qwen2.5-0.5B) how many guesses it would need to write a string at its spot in the code. Dummy values, names echoed from the key, well-known defaults and anything copied from the lines above take few guesses. Credentials take many.

![CredData findings](results/creddata/findings.png)

## In progress (Dec 22, 2026): off-the-shelf scanners

The same CredData rows, with true credentials as published (scrambled) and with their original values. Recall on true passwords:

| Detector | As published | Original values |
| --- | --- | --- |
| CredSweeper 1.21 (rules + ML) | 98% | 44% |
| cbx-secrets-detector-17M, on repos it was not trained on | 90% | 20% |
| detect-secrets | 50% | 11% |
| Betterleaks | 64% | 70% |
| Gitleaks 8.30 | 6% | 6% |

CredSweeper also misses strong real passwords: 99% as published, 78% original for passwords above 10^10 guesses. Tables: [scanners](results/creddata_tools/tools.md), [by password strength](results/creddata_tools/strata.md), [neural](results/creddata_neural/cbx.csv).

## Findings

All numbers are on [Samsung CredData](https://github.com/Samsung/CredData): 26,637 labeled candidates from 327 repos, half of them true credentials, 10 splits with train and test repos disjoint. Tables: [published](results/creddata/compare.md), [original values](results/creddata_original_first/compare.md).

### 1. CredData as published overstates every string scorer

CredData replaces each true credential, character by character, with a random one of the same class. Its download script checks out the source repos first, so the original values are still on disk at the same line and column ([eval/creddata_trees.py](eval/creddata_trees.py)). Comparing the two shows what the scrambling changes:

- **True values become random.** 69% of true passwords have human shapes such as `Aaaaa9999!` (1% would if they were random). The originals include `password` (true in 40 repos), `guest`, `postgres`, `secret`, `changeme` and `admin`. They are published as gibberish, which is what entropy and token efficiency reward. Non-secrets are left as they were.
- **True values stop repeating.** In the original files, 41% of true credentials already appear in the 20 lines above them (74% of keys: fixtures repeat them). Each occurrence is scrambled separately, so in the published files none do. Non-secrets repeat 40% of the time in both. Any model that reads context gets a free signal.

| F1 (ROC-AUC) | As published | Original values |
| --- | --- | --- |
| Gitleaks `generic-api-key` rule | 0.42 (0.66) | 0.40 (0.65) |
| Shannon entropy | 0.66 (0.63) | 0.66 (0.61) |
| [Token efficiency](https://lookingatcomputer.substack.com/p/rare-not-random) + word filter | 0.80 (0.89) | 0.72 (0.76) |
| LLM guesses, no context | 0.76 (0.85) | 0.71 (0.75) |
| LLM guesses, the value's own line | 0.85 (0.91) | 0.73 (0.80) |
| LLM guesses, 20 lines of context | 0.91 (0.96) | 0.76 (0.84) |
| **llmdp-scan as shipped** | **0.93 (0.99)** | **0.78 (0.85)** |
| Logistic regression on LLM scores + cheap features | 0.95 (0.98) | 0.75 (0.85) |

"Original values" scores each value at its first occurrence in the file, as the scanner does. Published CredData makes the problem look nearly solved. On the real values nothing reaches F1 0.8, and a regression trained on the benchmark loses 20 points.

### 2. What holds up on the original values

- **The LLM with context still ranks best**, by less than the benchmark suggests: ROC-AUC 0.85 against 0.76 for token efficiency + word filter. The gap is +0.11 (95% interval +0.04 to +0.16, resampling repos). Context is where it comes from: 0.75 → 0.80 → 0.84 for none, one line, 20 lines.
- **Only at a value's first occurrence.** Scored in place, repeats look predictable and ROC-AUC falls to 0.70, below token efficiency. The CLI lets the first occurrence in a file decide for the rest.
- **Passwords are where it differs most.** The shipped scanner finds 42% of true passwords; token efficiency + word filter finds 14%, the Gitleaks rule 5%.
- **Part of the remaining error is the labels.** 21% of true password rows hold a value (`password`, `admin`, `root`, ...) that is labeled false elsewhere in the dataset. No score of the string alone can get those right.

### 3. What did not work

- **Token DP** (summing over tokenizations, the original idea in [SPEC.md](SPEC.md)): no gain over the default tokenization at 77× the cost.
- **Word filters** (Nostril): they looked good on the published data and on our synthetic set, and lower ROC-AUC on the original values (0.87 → 0.82), because real passwords are words.
- **Value-blind slot typing** ([slot.py](llmdp_scan/slot.py)): judges whether a secret belongs at a position from how likely the model finds placeholders like `YOUR_API_KEY` there. At chance on CredData (PR-AUC 0.53 on a 9,000-row sample), whose candidates all sit in credential-looking slots.
- **Prompting the same model** "is this a secret?": near chance (synthetic set).
- **Our own first evaluation.** On the published data the scanner scored F1 0.93 and looked far ahead of token efficiency. Most of that was the scrambling.

## How the scanner decides ([router.py](llmdp_scan/router.py))

1. **Stage 0** ([stage0.py](llmdp_scan/stage0.py)): known provider formats (`AKIA…`, `ghp_…`, `sk_live_…`) flag; placeholders (`changeme`, `${API_KEY}`, `xxxx…`) skip.
2. **LLM**, at the value's first occurrence in the file: prompt = up to 20 lines of code through the opening quote; target = value + closing delimiter.
   - *guesses* = −log10 P(target | prompt).
   - *randomness* = that cost per character, as a fraction of what a random string of the same alphabet costs.
3. Flag when guesses ≥ 8 (10^8 tries) **and** randomness ≥ 0.5. Guesses alone flag long ordinary identifiers; randomness alone ranks short strings badly.

About 18 ms per candidate with 20 lines of context on an RTX 4060 laptop.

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
# Clone https://github.com/Samsung/CredData and run its download_data.py (keep its tmp/ folder), then:
python eval/creddata.py path/to/CredData data/creddata.csv
python eval/compare.py data/creddata.csv results/creddata                      # ~15 min on an RTX 4060

# Original values. These outputs hold real credentials that are public on GitHub: keep them out of any
# repository, never test whether a value is live, publish aggregate numbers only.
python eval/creddata_trees.py path/to/CredData /private/trees
python eval/creddata.py path/to/CredData /private/original_first.csv --tree /private/trees/original \
    --ids-from data/creddata.csv --first
python eval/compare.py /private/original_first.csv results/creddata_original_first
python eval/figure.py results

# Synthetic smoke set (fresh fake keys, so nothing can be memorized)
python eval/make_synthetic.py data/synthetic.csv
python eval/run_eval.py data/synthetic.csv results/synthetic                   # token DP + baselines, ~45 min
python eval/pareto.py data/synthetic.csv results/synthetic
```

`creddata.py --tree` without `--first` keeps each value in place ([results](results/creddata_original/compare.md)). `compare.py --slot` adds slot typing (7× slower).

## Layout

```
llmdp_scan/   router.py (decision)  dp.py (LLM scoring, token DP)  stage0.py  extract.py  slot.py  cli.py
eval/         creddata.py  creddata_trees.py  obfuscate.py  compare.py  variants.py  characterize.py
              tools.py  strata.py  windows.py  neural.py  train.py  figure.py  scorers.py (baselines)
              make_synthetic.py  run_eval.py  pareto.py  secretbench.py (untested converter)
results/      creddata/ (published)  creddata_original*/ (original values)  synthetic/
SPEC.md       the original plan and hypotheses
```

## Synthetic smoke set

540 generated candidates used to build the pipeline ([pareto.md](results/synthetic/pareto.md)). False positives at 95% recall: Shannon entropy 59%, token efficiency 47%, Nostril 33%, LLM token DP 27% (2.3 s per candidate), llmdp-scan as shipped 13% (3 ms per candidate, short contexts).

## Caveats and next steps

- The CredData maintainers [warn](https://github.com/Samsung/CredData#obfuscation) that obfuscation can affect tools. This measures by how much. Worth reporting upstream; scrambling one value consistently across a file would remove the repetition effect.
- CredData's candidates come from keyword-selected lines. A scan of every string in a repo is a different distribution, and nothing here measures it.
- SecretBench has real values and different labels (access requested Nov 27, 2026). It would test whether these results carry over and allow the memorization check: do leaked keys cost fewer guesses than fresh ones?
- Speed: candidates in one file share most of their context, so compute the prefix once and reuse its KV cache.
- Closest prior work: [Surprise Masking](https://arxiv.org/abs/2610.22988) (Oct 2026) scores text windows by language-model likelihood to filter private data, and tests on CredData; it predates the CredData results here. [Token efficiency](https://lookingatcomputer.substack.com/p/rare-not-random) (tokenizer only, no context), [Secretron](https://arxiv.org/abs/2608.04523) (supervised on SecretBench), detect-secrets' gibberish filter and Nostril (character models).
