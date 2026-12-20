# creddata_original_first.csv: 26637 candidates (50.4% secrets), 327 repos

Mean ± std over 10 splits with train and test repos disjoint. Thresholds and regressions are fit on the train half of results/creddata for F1; Gitleaks and the shipped scanner use their fixed thresholds. LLM guesses = -log10 P(value | context) under Qwen/Qwen2.5-0.5B. precision@6% reweights to a 6% positive rate. Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (2406 of 13438). 207 values longer than 300 chars were dropped.

ROC-AUC gap, shipped scanner minus token efficiency + word filter, all rows, repos resampled: +0.106 (95% interval +0.038 to +0.163).

|                                                                            | precision     | recall        | F1            | ROC-AUC       | PR-AUC        | FPR@95R       | precision@6%   |   ms/cand |
|:---------------------------------------------------------------------------|:--------------|:--------------|:--------------|:--------------|:--------------|:--------------|:---------------|----------:|
| Gitleaks generic-api-key                                                   | 0.920 ± 0.063 | 0.273 ± 0.187 | 0.397 ± 0.209 | 0.648 ± 0.095 | 0.615 ± 0.132 | 1.000 ± 0.000 | 0.540 ± 0.206  |     0.193 |
| Shannon entropy                                                            | 0.546 ± 0.084 | 0.798 ± 0.133 | 0.639 ± 0.070 | 0.607 ± 0.052 | 0.574 ± 0.060 | 0.729 ± 0.089 | 0.079 ± 0.011  |     0.004 |
| token efficiency (cl100k)                                                  | 0.695 ± 0.127 | 0.703 ± 0.075 | 0.690 ± 0.066 | 0.744 ± 0.035 | 0.685 ± 0.070 | 0.419 ± 0.140 | 0.154 ± 0.051  |     0.006 |
| token efficiency + word filter                                             | 0.757 ± 0.149 | 0.664 ± 0.079 | 0.696 ± 0.066 | 0.762 ± 0.040 | 0.728 ± 0.072 | 0.451 ± 0.324 | 0.223 ± 0.101  |     0.026 |
| number of tokens (cl100k)                                                  | 0.692 ± 0.186 | 0.659 ± 0.165 | 0.638 ± 0.071 | 0.733 ± 0.045 | 0.722 ± 0.073 | 0.615 ± 0.109 | 0.174 ± 0.087  |     0.006 |
| LLM guesses, no context                                                    | 0.651 ± 0.090 | 0.726 ± 0.091 | 0.680 ± 0.063 | 0.747 ± 0.027 | 0.757 ± 0.053 | 0.464 ± 0.128 | 0.121 ± 0.029  |     3.406 |
| LLM guesses, own line as context                                           | 0.720 ± 0.043 | 0.742 ± 0.077 | 0.729 ± 0.048 | 0.798 ± 0.043 | 0.791 ± 0.055 | 0.246 ± 0.121 | 0.160 ± 0.051  |     3.406 |
| LLM guesses, 20 lines of context                                           | 0.813 ± 0.066 | 0.735 ± 0.077 | 0.772 ± 0.071 | 0.839 ± 0.046 | 0.834 ± 0.064 | 0.110 ± 0.027 | 0.250 ± 0.061  |    18.112 |
| LLM randomness, 20 lines (cost per char / random)                          | 0.741 ± 0.092 | 0.660 ± 0.097 | 0.697 ± 0.093 | 0.781 ± 0.067 | 0.652 ± 0.097 | 0.168 ± 0.034 | 0.183 ± 0.054  |    18.112 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.804 ± 0.061 | 0.762 ± 0.070 | 0.782 ± 0.065 | 0.853 ± 0.049 | 0.846 ± 0.062 | 0.044 ± 0.008 | 0.237 ± 0.047  |    18.112 |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.666 ± 0.112 | 0.655 ± 0.096 | 0.651 ± 0.066 | 0.716 ± 0.044 | 0.688 ± 0.045 | 0.385 ± 0.151 | 0.137 ± 0.060  |     0.026 |
| logreg: same + LLM scores                                                  | 0.863 ± 0.054 | 0.685 ± 0.087 | 0.763 ± 0.073 | 0.806 ± 0.047 | 0.797 ± 0.066 | 0.053 ± 0.008 | 0.331 ± 0.077  |    18.138 |

## Recall by slice

|                                                                            | recall        | recall Password   | recall Key    | recall, human-shaped passwords   |
|:---------------------------------------------------------------------------|:--------------|:------------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                                                   | 0.273 ± 0.187 | 0.053 ± 0.019     | 0.658 ± 0.164 | 0.009 ± 0.005                    |
| Shannon entropy                                                            | 0.798 ± 0.133 | 0.451 ± 0.255     | 0.937 ± 0.054 | 0.397 ± 0.280                    |
| token efficiency (cl100k)                                                  | 0.703 ± 0.075 | 0.246 ± 0.049     | 0.866 ± 0.052 | 0.101 ± 0.026                    |
| token efficiency + word filter                                             | 0.664 ± 0.079 | 0.144 ± 0.030     | 0.857 ± 0.054 | 0.064 ± 0.022                    |
| number of tokens (cl100k)                                                  | 0.659 ± 0.165 | 0.209 ± 0.203     | 0.820 ± 0.121 | 0.105 ± 0.140                    |
| LLM guesses, no context                                                    | 0.726 ± 0.091 | 0.166 ± 0.046     | 0.915 ± 0.058 | 0.085 ± 0.053                    |
| LLM guesses, own line as context                                           | 0.742 ± 0.077 | 0.244 ± 0.047     | 0.925 ± 0.053 | 0.139 ± 0.045                    |
| LLM guesses, 20 lines of context                                           | 0.735 ± 0.077 | 0.252 ± 0.036     | 0.908 ± 0.058 | 0.139 ± 0.032                    |
| LLM randomness, 20 lines (cost per char / random)                          | 0.660 ± 0.097 | 0.310 ± 0.040     | 0.840 ± 0.089 | 0.243 ± 0.033                    |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.762 ± 0.070 | 0.418 ± 0.025     | 0.898 ± 0.063 | 0.303 ± 0.034                    |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.655 ± 0.096 | 0.196 ± 0.031     | 0.843 ± 0.125 | 0.090 ± 0.030                    |
| logreg: same + LLM scores                                                  | 0.685 ± 0.087 | 0.183 ± 0.028     | 0.884 ± 0.066 | 0.109 ± 0.023                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM guesses, no context |   LLM guesses, 20 lines of context |   llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |   logreg: same + LLM scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|--------------------------:|-----------------------------------:|-----------------------------------------------------------------------------:|----------------------------:|
| Password        | secret (recall)        | 1396 |                       0.06 |                             0.14 |                      0.12 |                               0.27 |                                                                         0.44 |                        0.23 |
| Password        | non-secret (flag rate) | 1761 |                       0    |                             0.05 |                      0.19 |                               0.15 |                                                                         0.14 |                        0.06 |
| Key             | secret (recall)        |  322 |                       0.51 |                             0.88 |                      0.91 |                               0.93 |                                                                         0.91 |                        0.89 |
| Key             | non-secret (flag rate) | 1459 |                       0.01 |                             0.12 |                      0.3  |                               0.2  |                                                                         0.23 |                        0.1  |
| UUID            | secret (recall)        |  906 |                       0.01 |                             0.99 |                      1    |                               0.97 |                                                                         0.96 |                        0.96 |
| UUID            | non-secret (flag rate) |   72 |                       0.01 |                             0.17 |                      0.17 |                               0.1  |                                                                         0.08 |                        0.07 |
| Auth            | secret (recall)        |  281 |                       0.19 |                             0.82 |                      0.79 |                               0.78 |                                                                         0.75 |                        0.7  |
| Auth            | non-secret (flag rate) |  581 |                       0.01 |                             0.06 |                      0.26 |                               0.25 |                                                                         0.21 |                        0.14 |
| Token           | secret (recall)        |  193 |                       0.5  |                             0.74 |                      0.79 |                               0.88 |                                                                         0.82 |                        0.83 |
| Token           | non-secret (flag rate) |  452 |                       0.02 |                             0.08 |                      0.12 |                               0.17 |                                                                         0.33 |                        0.17 |
| Secret          | secret (recall)        |  285 |                       0.59 |                             0.74 |                      0.76 |                               0.86 |                                                                         0.76 |                        0.67 |
| Secret          | non-secret (flag rate) |  210 |                       0.01 |                             0.03 |                      0.14 |                               0.11 |                                                                         0.12 |                        0.06 |
| API             | secret (recall)        |   40 |                       0.35 |                             0.72 |                      0.72 |                               0.72 |                                                                         0.88 |                        0.8  |
| API             | non-secret (flag rate) |  281 |                       0    |                             0.19 |                      0.24 |                               0.21 |                                                                         0.2  |                        0.2  |
| URL Credentials | secret (recall)        |  114 |                       0    |                             0.03 |                      0.05 |                               0.05 |                                                                         0.16 |                        0.05 |
| URL Credentials | non-secret (flag rate) |  102 |                       0    |                             0    |                      0.01 |                               0.01 |                                                                         0.15 |                        0.07 |
| NTLM Token      | secret (recall)        |  117 |                       0    |                             1    |                      1    |                               1    |                                                                         0.97 |                        1    |
| Credential      | non-secret (flag rate) |  104 |                       0    |                             0.02 |                      0.24 |                               0.13 |                                                                         0.17 |                        0.09 |
