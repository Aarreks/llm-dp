# creddata_faithful_first.csv: 26558 candidates (50.6% secrets), 327 repos

Mean ± std over 10 splits with train and test repos disjoint. Thresholds and regressions are fit on the train half for F1; Gitleaks and the shipped scanner use their fixed thresholds. LLM guesses = -log10 P(value | context) under Qwen/Qwen2.5-0.5B. precision@6% reweights to a 6% positive rate. Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (2406 of 13438). 208 values longer than 300 chars were dropped.

ROC-AUC gap, shipped scanner minus token efficiency + word filter, all rows, repos resampled: +0.133 (95% interval +0.098 to +0.190).

|                                                                            | precision     | recall        | F1            | ROC-AUC       | PR-AUC        | FPR@95R       | precision@6%   |   ms/cand |
|:---------------------------------------------------------------------------|:--------------|:--------------|:--------------|:--------------|:--------------|:--------------|:---------------|----------:|
| Gitleaks generic-api-key                                                   | 0.929 ± 0.055 | 0.278 ± 0.171 | 0.408 ± 0.191 | 0.651 ± 0.090 | 0.620 ± 0.126 | 1.000 ± 0.000 | 0.561 ± 0.187  |     0.2   |
| Shannon entropy                                                            | 0.548 ± 0.083 | 0.872 ± 0.118 | 0.664 ± 0.065 | 0.639 ± 0.061 | 0.602 ± 0.075 | 0.724 ± 0.084 | 0.080 ± 0.012  |     0.004 |
| token efficiency (cl100k)                                                  | 0.753 ± 0.112 | 0.716 ± 0.084 | 0.724 ± 0.044 | 0.775 ± 0.028 | 0.703 ± 0.062 | 0.810 ± 0.067 | 0.198 ± 0.073  |     0.006 |
| token efficiency + word filter                                             | 0.825 ± 0.107 | 0.681 ± 0.078 | 0.737 ± 0.035 | 0.785 ± 0.036 | 0.741 ± 0.066 | 1.000 ± 0.000 | 0.287 ± 0.103  |     0.029 |
| number of tokens (cl100k)                                                  | 0.711 ± 0.193 | 0.597 ± 0.134 | 0.628 ± 0.098 | 0.753 ± 0.047 | 0.738 ± 0.071 | 0.865 ± 0.053 | 0.195 ± 0.103  |     0.006 |
| LLM guesses, no context                                                    | 0.681 ± 0.097 | 0.766 ± 0.079 | 0.714 ± 0.056 | 0.796 ± 0.020 | 0.799 ± 0.035 | 0.788 ± 0.091 | 0.139 ± 0.041  |     3.965 |
| LLM guesses, own line as context                                           | 0.741 ± 0.021 | 0.836 ± 0.049 | 0.785 ± 0.024 | 0.850 ± 0.030 | 0.838 ± 0.033 | 0.615 ± 0.176 | 0.173 ± 0.047  |     3.965 |
| LLM guesses, 20 lines of context                                           | 0.843 ± 0.047 | 0.837 ± 0.053 | 0.840 ± 0.043 | 0.898 ± 0.030 | 0.887 ± 0.041 | 0.513 ± 0.173 | 0.291 ± 0.067  |    20.249 |
| LLM randomness, 20 lines (cost per char / random)                          | 0.765 ± 0.066 | 0.896 ± 0.030 | 0.824 ± 0.043 | 0.850 ± 0.038 | 0.720 ± 0.059 | 0.323 ± 0.060 | 0.197 ± 0.044  |    20.249 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.834 ± 0.044 | 0.898 ± 0.031 | 0.864 ± 0.036 | 0.919 ± 0.024 | 0.917 ± 0.027 | 0.394 ± 0.235 | 0.272 ± 0.047  |    20.249 |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.649 ± 0.114 | 0.682 ± 0.101 | 0.656 ± 0.070 | 0.729 ± 0.053 | 0.698 ± 0.043 | 0.790 ± 0.088 | 0.126 ± 0.051  |     0.029 |
| logreg: same + LLM scores                                                  | 0.848 ± 0.045 | 0.850 ± 0.052 | 0.848 ± 0.039 | 0.914 ± 0.024 | 0.892 ± 0.030 | 0.381 ± 0.200 | 0.296 ± 0.064  |    20.278 |

## Recall by slice

|                                                                            | recall        | recall Password   | recall Key    | recall, human-shaped passwords   |
|:---------------------------------------------------------------------------|:--------------|:------------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                                                   | 0.278 ± 0.171 | 0.063 ± 0.022     | 0.677 ± 0.141 | 0.008 ± 0.005                    |
| Shannon entropy                                                            | 0.872 ± 0.118 | 0.639 ± 0.254     | 0.964 ± 0.041 | 0.603 ± 0.281                    |
| token efficiency (cl100k)                                                  | 0.716 ± 0.084 | 0.308 ± 0.101     | 0.873 ± 0.061 | 0.167 ± 0.103                    |
| token efficiency + word filter                                             | 0.681 ± 0.078 | 0.201 ± 0.052     | 0.868 ± 0.056 | 0.119 ± 0.054                    |
| number of tokens (cl100k)                                                  | 0.597 ± 0.134 | 0.107 ± 0.155     | 0.754 ± 0.105 | 0.053 ± 0.138                    |
| LLM guesses, no context                                                    | 0.766 ± 0.079 | 0.264 ± 0.107     | 0.944 ± 0.040 | 0.188 ± 0.104                    |
| LLM guesses, own line as context                                           | 0.836 ± 0.049 | 0.491 ± 0.070     | 0.959 ± 0.031 | 0.393 ± 0.063                    |
| LLM guesses, 20 lines of context                                           | 0.837 ± 0.053 | 0.508 ± 0.073     | 0.959 ± 0.032 | 0.408 ± 0.072                    |
| LLM randomness, 20 lines (cost per char / random)                          | 0.896 ± 0.030 | 0.741 ± 0.087     | 0.953 ± 0.033 | 0.678 ± 0.082                    |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.898 ± 0.031 | 0.698 ± 0.049     | 0.954 ± 0.032 | 0.608 ± 0.049                    |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.682 ± 0.101 | 0.260 ± 0.104     | 0.856 ± 0.118 | 0.140 ± 0.112                    |
| logreg: same + LLM scores                                                  | 0.850 ± 0.052 | 0.557 ± 0.101     | 0.956 ± 0.032 | 0.462 ± 0.098                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM guesses, no context |   LLM guesses, 20 lines of context |   llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |   logreg: same + LLM scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|--------------------------:|-----------------------------------:|-----------------------------------------------------------------------------:|----------------------------:|
| Password        | secret (recall)        | 1263 |                       0.07 |                             0.22 |                      0.23 |                               0.48 |                                                                         0.72 |                        0.62 |
| Password        | non-secret (flag rate) | 1518 |                       0    |                             0.06 |                      0.17 |                               0.12 |                                                                         0.14 |                        0.15 |
| Key             | secret (recall)        |  267 |                       0.52 |                             0.89 |                      0.95 |                               0.96 |                                                                         0.95 |                        0.95 |
| Key             | non-secret (flag rate) | 1490 |                       0.01 |                             0.12 |                      0.28 |                               0.15 |                                                                         0.23 |                        0.18 |
| UUID            | secret (recall)        | 1086 |                       0.01 |                             0.99 |                      1    |                               0.99 |                                                                         0.99 |                        0.99 |
| UUID            | non-secret (flag rate) |   67 |                       0.01 |                             0.09 |                      0.09 |                               0.04 |                                                                         0.03 |                        0.01 |
| Auth            | secret (recall)        |  344 |                       0.3  |                             0.86 |                      0.88 |                               0.9  |                                                                         0.97 |                        0.91 |
| Auth            | non-secret (flag rate) |  505 |                       0.02 |                             0.08 |                      0.18 |                               0.16 |                                                                         0.25 |                        0.22 |
| Token           | secret (recall)        |  226 |                       0.61 |                             0.79 |                      0.91 |                               0.98 |                                                                         0.97 |                        0.97 |
| Token           | non-secret (flag rate) |  436 |                       0.01 |                             0.07 |                      0.05 |                               0.1  |                                                                         0.32 |                        0.31 |
| Secret          | secret (recall)        |  278 |                       0.59 |                             0.75 |                      0.86 |                               0.93 |                                                                         0.97 |                        0.96 |
| Secret          | non-secret (flag rate) |  232 |                       0.01 |                             0.02 |                      0.09 |                               0.08 |                                                                         0.09 |                        0.11 |
| API             | secret (recall)        |  138 |                       0.12 |                             0.2  |                      0.93 |                               0.89 |                                                                         0.99 |                        0.94 |
| API             | non-secret (flag rate) |  285 |                       0    |                             0.19 |                      0.18 |                               0.17 |                                                                         0.21 |                        0.24 |
| URL Credentials | secret (recall)        |   74 |                       0    |                             0.36 |                      0.09 |                               0.22 |                                                                         0.36 |                        0.34 |
| URL Credentials | non-secret (flag rate) |   82 |                       0    |                             0    |                      0.02 |                               0.02 |                                                                         0.1  |                        0.2  |
| NTLM Token      | secret (recall)        |  117 |                       0    |                             1    |                      1    |                               1    |                                                                         1    |                        1    |
| Nonce           | secret (recall)        |   75 |                       0.09 |                             0.87 |                      0.91 |                               0.91 |                                                                         0.99 |                        0.97 |
| Nonce           | non-secret (flag rate) |   25 |                       0    |                             0    |                      0.04 |                               0.28 |                                                                         0.28 |                        0.28 |
