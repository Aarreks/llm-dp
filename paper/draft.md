# Scrambled Secrets: How Obfuscating Credentials Distorts Secret-Detection Benchmarks

Draft, December 2026.

## Abstract

Secret detectors are trained and compared on CredData, a widely used public benchmark of credentials in source code. To avoid redistributing live credentials, CredData replaces every character of each true credential with a random one of the same class, and leaves the non-secrets as they were. We recover the original values from the benchmark's own pinned source commits and score the same labeled rows both ways. The scrambling turns human-chosen passwords into random strings and breaks the repetition of values within a file. Learned and randomness-based detectors look far better than they are: CredSweeper finds 98% of true passwords on the published benchmark and 44% of the same passwords with their real values; a neural detector evaluated on repositories it never trained on falls from 90% to 20%; OpenAI Privacy Filter, which reports CredData scores in its model card, falls from 90% to 37%. Two pattern-based tools, Gitleaks and Betterleaks, do not fall. The effect is confined to secrets that people choose or reuse: on a second benchmark whose real secrets are almost all random strings, applying the same scramble inflates little except passwords. A structure-preserving scramble, which swaps words for similar words and keeps repeats consistent, closes 70% to 82% of the password-recall gap for the affected detectors without publishing the original values of anything but common defaults. The damage carries into training: at the same false-alarm rate, a classifier trained on the published data finds 21% of real passwords, one trained on the structure-preserving version finds 53%, and one trained on the real values finds 64%.

## 1. Problem

A public benchmark of leaked credentials has to hide the credentials. The usual way is to replace each value with a random one of the same shape. CredData [1] does this and warns that it "can make the side effects to the detection performance of several tools". We found no study that measures how large those effects are. They matter because CredData scores are now used to compare open-source scanners, to train them (CredSweeper [2], cbx-secrets-detector [3]), and to report on general privacy models (OpenAI Privacy Filter [4], Surprise Masking [5]).

The problem is that the scramble touches only one class. True credentials become random; non-secrets keep their real text. "Looks random" then predicts the label better than it does in real code.

**Contributions.** (1) A paired version of CredData with four spellings of the same true credentials. (2) A measurement of what the scramble does to seven detectors, and which credentials it affects. (3) A control: the same scramble applied to an independent benchmark that was released with its real values. (4) A scramble that keeps the properties detectors rely on. (5) A test of whether scrambled training data also mis-trains detectors.

## 2. Method

CredData ships labels plus a script that checks out 337 public repositories at pinned commits, copies the labeled files and scrambles them in the copy. The checkouts still hold the original text at the same line and column. We drop 4 repositories whose files cannot be checked out on Windows. That leaves 65,859 labeled rows (14,981 true), of which 25,912 have a single-line value and are not exact repeats (13,438 true, 2,561 of them passwords).

| Version | How a true credential is written |
| --- | --- |
| **Published** | CredData's scramble, drawn independently at every occurrence |
| **Consistent** | The same scramble, but a value that repeats in a file gets the same replacement each time |
| **Structure-preserving** | Consistent, and word-like values are rebuilt from similar parts (Section 6) |
| **Original** | The text in the source repository |

Everything else (files, labels, non-secrets, line and column positions) is identical, so any change in score is caused by the spelling of true credentials.

**Detectors.** Gitleaks 8.30 and Betterleaks (patterns plus filters), detect-secrets (patterns plus entropy), and CredSweeper 1.21 with and without its ML filter, run on whole file trees with default rules and no live verification. cbx-secrets-detector-17M, scored only on the repositories missing from its published training list, and OpenAI Privacy Filter (`secret` class), run on text windows around each value.

**Scoring.** A row counts as found when the detector reports its line, or reports another copy of the same value in the same file, so tools that list each secret once are not penalized. Neural detectors must overlap the value itself. Intervals are 95% bootstrap intervals over whole repositories.

## 3. What scrambling changes

| True passwords (n = 2,561) | Published | Consistent | Structure-preserving | Original |
| --- | --- | --- | --- | --- |
| Word-like (Nostril) | 14% | 15% | 62% | 71% |
| Median guesses to crack (zxcvbn) | 10^9.0 | 10^9.0 | 10^5.2 | 10^4.7 |
| Crackable in under 10^6 guesses | 12% | 12% | 56% | 61% |
| Already visible in the 20 lines above | 0% | 31% | 35% | 39% |

Two properties are lost. **Guessability:** real passwords are words and defaults; published ones are strings such as `awartoda`. **Repetition:** over all true credentials, 41% of values already appear in the 20 lines above them in the original files, and none do as published. Non-secrets repeat 40% of the time in both. Long keys barely change on the first property but lose the second.

## 4. What it does to detectors

![Password recall by detector](../results/creddata_tools/detectors.png)

| Password recall | Published | Consistent | Structure-preserving | Original | Change, 95% interval |
| --- | --- | --- | --- | --- | --- |
| CredSweeper, rules + ML | 98% | 91% | 59% | 44% | −62 to −48 points |
| CredSweeper, rules only | 99% | 93% | 86% | 80% | −25 to −15 |
| cbx-secrets-detector, held-out repos | 90% | 77% | 38% | 20% | −77 to −61 |
| OpenAI Privacy Filter (5,000 rows) | 90% | 84% | 51% | 37% | −60 to −46 |
| detect-secrets | 50% | 50% | 18% | 11% | −48 to −32 |
| Betterleaks | 64% | 65% | 70% | 70% | +3 to +9 |
| Gitleaks | 6% | 7% | 8% | 6% | −4 to +3 |

**On passwords, the ranking changes.** As published, CredSweeper with its ML filter is far ahead of Betterleaks (98% to 64%). On the real values it is behind (44% to 70%). This does not carry over to all credentials: passwords are 17% of them, and over all rows CredSweeper still leads on real values (F1 0.91 to 0.64) while flagging 0.8% of non-secrets against 7.5%.

**Pattern-based tools are not immune.** Gitleaks and Betterleaks do not drop, but CredSweeper without its ML filter does, from 99% to 80%, because its rules also filter values by how they look.

**It is not only trivial passwords.** A detector may be right to ignore `password`. But for real passwords that take more than 10^10 guesses, CredSweeper still falls from 99% to 78%, and for those between 10^6 and 10^10 from 99% to 43%. Dropping every password whose value the same files also label as a non-secret leaves 2,088 rows and a fall from 99% to 52%. Weighting every repository equally gives 97% to 40% ([robustness table](../results/creddata_tools/strata.md)).

**The drop comes from the two lost properties and little else.** We group every true credential by whether its real value is guessable (under 10^8 guesses) and whether it repeats nearby ([table](../results/mechanism/mechanism.md)). For values that are neither, the four affected detectors (both neural models, CredSweeper, detect-secrets) find 5 to 12 points fewer with the real value. For guessable values they find 38 to 73 points fewer. Repetition alone matters clearly only for cbx-secrets-detector (25 points).

**Two causes, and they hit different methods.** For scorers that look at the string alone, repetition is irrelevant and lost guessability explains the whole drop (token efficiency: ROC-AUC 0.88 published, 0.88 consistent, 0.76 original). For a language model that scores a value given the code above it, repetition explains most of it (0.98 published, 0.74 consistent, 0.69 original): once a real key appears twice, the second copy is easy to predict. Scoring each value at its first occurrence recovers 0.88.

## 5. Control: a benchmark with real values

If the explanation is right, scrambling should do nothing to secrets that are already random and not repeated. We test this on an independent dataset of strings from GitHub issues, released with its real values under CC BY 4.0 [10]. Its annotators were told that passwords are "typically not dictionary words", so its 5,487 usable true secrets are mostly random: 1% of the non-password ones and 27% of the 230 passwords are word-like, against 71% of CredData's passwords. We add an equal number of its non-secrets and apply CredData's own scramble code.

| Recall | Other secrets, scrambled | Other secrets, real | Passwords, scrambled | Passwords, real |
| --- | --- | --- | --- | --- |
| OpenAI Privacy Filter (4,000 rows) | 85% | 85% | 53% | 48% |
| cbx-secrets-detector (rows outside its training split) | 85% | 82% | 74% | 56% |
| CredSweeper, rules + ML | 75% | 78% | 69% | 61% |
| detect-secrets | 21% | 25% | 23% | 17% |
| Betterleaks | 56% | 62% | 53% | 51% |
| Gitleaks | 56% | 62% | 19% | 20% |

For random secrets the inflation is almost gone (at most 3 points, for cbx-secrets-detector). Most scanners do slightly better on the real values, because the scramble also breaks key formats that it does not recognize and that patterns rely on. For passwords the drop returns, smaller than on CredData. The intervals exclude zero for CredSweeper (−12 to −3 points), detect-secrets (−10 to −2) and cbx-secrets-detector (−37 to −4, from only 27 rows), but not for Privacy Filter (−11 to +1, 80 rows).

The same split appears secret by secret on both benchmarks ([table](../results/mechanism/mechanism.md)):

| CredSweeper: change when the real value is restored | CredData | Issue reports |
| --- | --- | --- |
| Neither guessable nor repeated | −6 points (n = 5,855) | +3 (n = 5,016) |
| Repeated only | −3 (5,239) | +1 (393) |
| Guessable only | −61 (1,076) | −14 (43) |
| Both | −68 (1,268) | −18 (33) |

## 6. A structure-preserving scramble

For each distinct true value in a file: (1) split it into dictionary words, years, keyboard runs and leftover characters with zxcvbn's matchers; (2) swap each word for another from the same frequency list with the same length and similar rank; (3) draw a new year and keep runs; (4) use CredData's scramble for leftover characters and for values that are mostly not words; (5) use one replacement for every copy in the file. Values that are nobody's secret (under 1,000 guesses, or a true credential in three or more unrelated repositories) are kept. That is 32% of password rows, almost all of them defaults such as `postgres`.

Across the seven string and language-model scorers in our variants table, the mean F1 error against the original values falls from 0.133 (published) to 0.030. For the five detectors with a password gap, it closes 70% to 82% of the gap. What remains is mostly project-specific words that no public list contains.

## 7. Does scrambled data also mis-train detectors?

We fine-tune the same encoder (ettin-encoder-17m, the base of cbx-secrets-detector) four times, once per version, to classify a marked value in its context. Rows, labels and folds are identical; only the spelling of true credentials differs. One repository holds 24% of CredData, so we keep at most 100 rows per repository (11,535 rows, 327 repositories). Results are out-of-fold over five repository-disjoint folds and three seeds ([full tables](../results/creddata_train/ettin-encoder-17m.md)).

| Trained on | F1 on published | F1 on real values | Real passwords found | Same, at 5% false alarms |
| --- | --- | --- | --- | --- |
| Published | 0.95 | 0.67 (0.62 to 0.71) | 22% | 21% (15 to 29) |
| Consistent | 0.95 | 0.74 (0.70 to 0.78) | 28% | 26% (19 to 37) |
| Structure-preserving | 0.93 | 0.83 (0.80 to 0.86) | 68% | 53% (42 to 62) |
| Original | 0.91 | 0.86 (0.84 to 0.88) | 81% | 64% (53 to 72) |

**The benchmark rewards the wrong model.** On published data the model trained on published data looks best and the one trained on real values looks worst. On real values the order is reversed.

**Published data teaches a shortcut.** Almost no true value repeats near itself in the published files, while 41% of non-secrets do, so "it appears twice" becomes evidence of a non-secret. Tested on the consistent version, the published-trained model finds 95% of true values that appear once and 52% of those that repeat. Training on the consistent version removes the gap (95% and 96%). It does not teach the model that passwords can be words; that takes the structure-preserving version.

**Part of the gain is a looser threshold.** At the default threshold the models trained on more realistic data also flag more non-secrets (5% published, 9% structure-preserving, 11% original). The last column removes this by fixing the false-alarm rate: the password gain shrinks from 46 to 31 points and the intervals still do not overlap.

## 8. Limits

- The large effect is shown on one benchmark. The second one supports the explanation but has few human-chosen secrets. SecretBench has more, and needs an access agreement that we do not have yet.
- In the issue reports, the value is cut out of a longer matched string by one rule. It works for 95% of true rows and 66% of non-secrets, and some labels look wrong (code fragments marked as secrets).
- CredData's rows come from CredSweeper's own rules, so rules-only recall near 100% on published data is by construction. The comparison between versions is unaffected.
- The original values have been public on GitHub for years, and language models may have seen them. That would lower likelihood scores on original values only, and we cannot separate it from guessability here.
- The structure-preserving scramble reveals length, character classes and the approximate popularity of a password's words. A release would need a secret seed and a check against the original values.
- The training experiment uses one small encoder. We did not retrain CredSweeper or any released detector.
- cbx-secrets-detector and Privacy Filter see windows of up to 1,300 characters plus the value, not whole files.

## 9. Ethics

The original values are public in the source repositories. We never tested whether any credential works, publish only aggregate numbers, and do not redistribute the recovered values. The CredData maintainers have not yet been contacted; that should happen before submission.

## 10. Recommendations

Report password recall separately. Treat CredData F1 for learned, entropy or likelihood-based detectors as an upper bound. Do not train on it without repairing the scramble. When releasing obfuscated secrets, replace words with words, and use one replacement per value.

## References

[1] Samsung CredData, github.com/Samsung/CredData (commit 9301fa6). [2] Samsung CredSweeper 1.21.1. [3] CobuildX-AI/cbx-secrets-detector-17M v0.2. [4] Model Card for OpenAI Privacy Filter, arXiv 2608.18274. [5] Tyagi et al., Surprise Masking, arXiv 2610.22988. [6] Rice, Rare Not Random (token efficiency), 2026. [7] Basak et al., SecretBench, arXiv 2303.06729. [8] From Data Leak to Secret Misses, arXiv 2601.22946 (duplication in SecretBench). [9] Arp et al., Dos and Don'ts of Machine Learning in Computer Security, USENIX Security 2022. [10] Ahmed et al., Secret Leak Detection in Software Issue Reports using LLMs, data at doi 10.5281/zenodo.19622962.
