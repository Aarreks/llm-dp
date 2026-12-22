# creddata_faithful.csv: 26558 candidates (50.6% secrets), 327 repos

Mean ± std over 10 splits with train and test repos disjoint. Thresholds and regressions are fit on the train half for F1; Gitleaks and the shipped scanner use their fixed thresholds. LLM guesses = -log10 P(value | context) under Qwen/Qwen2.5-0.5B. precision@6% reweights to a 6% positive rate. Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (2406 of 13438). 208 values longer than 300 chars were dropped.

ROC-AUC gap, shipped scanner minus token efficiency + word filter, all rows, repos resampled: -0.079 (95% interval -0.240 to +0.109).

|                                                                            | precision     | recall        | F1            | ROC-AUC       | PR-AUC        | FPR@95R       | precision@6%   |   ms/cand |
|:---------------------------------------------------------------------------|:--------------|:--------------|:--------------|:--------------|:--------------|:--------------|:---------------|----------:|
| Gitleaks generic-api-key                                                   | 0.940 ± 0.041 | 0.280 ± 0.175 | 0.411 ± 0.194 | 0.655 ± 0.091 | 0.625 ± 0.127 | 1.000 ± 0.000 | 0.592 ± 0.166  |     0.23  |
| Shannon entropy                                                            | 0.548 ± 0.083 | 0.872 ± 0.118 | 0.664 ± 0.065 | 0.639 ± 0.061 | 0.602 ± 0.075 | 0.724 ± 0.084 | 0.080 ± 0.012  |     0.004 |
| token efficiency (cl100k)                                                  | 0.753 ± 0.112 | 0.716 ± 0.084 | 0.724 ± 0.044 | 0.775 ± 0.028 | 0.703 ± 0.062 | 0.810 ± 0.067 | 0.198 ± 0.073  |     0.006 |
| token efficiency + word filter                                             | 0.825 ± 0.107 | 0.681 ± 0.078 | 0.737 ± 0.035 | 0.785 ± 0.036 | 0.741 ± 0.066 | 1.000 ± 0.000 | 0.287 ± 0.103  |     0.029 |
| number of tokens (cl100k)                                                  | 0.711 ± 0.193 | 0.597 ± 0.134 | 0.628 ± 0.098 | 0.753 ± 0.047 | 0.738 ± 0.071 | 0.865 ± 0.053 | 0.195 ± 0.103  |     0.006 |
| LLM guesses, no context                                                    | 0.682 ± 0.096 | 0.765 ± 0.080 | 0.715 ± 0.055 | 0.796 ± 0.021 | 0.800 ± 0.036 | 0.800 ± 0.083 | 0.140 ± 0.040  |     5.266 |
| LLM guesses, own line as context                                           | 0.756 ± 0.026 | 0.826 ± 0.054 | 0.788 ± 0.024 | 0.850 ± 0.032 | 0.839 ± 0.034 | 0.651 ± 0.157 | 0.186 ± 0.055  |     5.266 |
| LLM guesses, 20 lines of context                                           | 0.574 ± 0.172 | 0.834 ± 0.248 | 0.626 ± 0.028 | 0.737 ± 0.083 | 0.779 ± 0.024 | 0.849 ± 0.122 | 0.113 ± 0.095  |    20.275 |
| LLM randomness, 20 lines (cost per char / random)                          | 0.523 ± 0.148 | 0.889 ± 0.226 | 0.615 ± 0.043 | 0.693 ± 0.090 | 0.651 ± 0.018 | 0.867 ± 0.125 | 0.080 ± 0.039  |    20.275 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.828 ± 0.027 | 0.631 ± 0.098 | 0.711 ± 0.061 | 0.749 ± 0.082 | 0.802 ± 0.027 | 0.831 ± 0.118 | 0.258 ± 0.039  |    20.275 |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.651 ± 0.119 | 0.682 ± 0.142 | 0.653 ± 0.090 | 0.736 ± 0.064 | 0.715 ± 0.037 | 0.777 ± 0.087 | 0.130 ± 0.059  |     0.029 |
| logreg: same + LLM scores                                                  | 0.706 ± 0.113 | 0.724 ± 0.145 | 0.696 ± 0.077 | 0.790 ± 0.064 | 0.800 ± 0.030 | 0.748 ± 0.109 | 0.157 ± 0.044  |    20.304 |

## Recall by slice

|                                                                            | recall        | recall Password   | recall Key    | recall, human-shaped passwords   |
|:---------------------------------------------------------------------------|:--------------|:------------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                                                   | 0.280 ± 0.175 | 0.071 ± 0.022     | 0.696 ± 0.151 | 0.009 ± 0.005                    |
| Shannon entropy                                                            | 0.872 ± 0.118 | 0.639 ± 0.254     | 0.964 ± 0.041 | 0.603 ± 0.281                    |
| token efficiency (cl100k)                                                  | 0.716 ± 0.084 | 0.308 ± 0.101     | 0.873 ± 0.061 | 0.167 ± 0.103                    |
| token efficiency + word filter                                             | 0.681 ± 0.078 | 0.201 ± 0.052     | 0.868 ± 0.056 | 0.119 ± 0.054                    |
| number of tokens (cl100k)                                                  | 0.597 ± 0.134 | 0.107 ± 0.155     | 0.754 ± 0.105 | 0.053 ± 0.138                    |
| LLM guesses, no context                                                    | 0.765 ± 0.080 | 0.260 ± 0.105     | 0.943 ± 0.040 | 0.186 ± 0.102                    |
| LLM guesses, own line as context                                           | 0.826 ± 0.054 | 0.469 ± 0.069     | 0.958 ± 0.032 | 0.368 ± 0.061                    |
| LLM guesses, 20 lines of context                                           | 0.834 ± 0.248 | 0.820 ± 0.289     | 0.764 ± 0.375 | 0.789 ± 0.318                    |
| LLM randomness, 20 lines (cost per char / random)                          | 0.889 ± 0.226 | 0.895 ± 0.220     | 0.842 ± 0.328 | 0.881 ± 0.246                    |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.631 ± 0.098 | 0.521 ± 0.045     | 0.606 ± 0.267 | 0.446 ± 0.043                    |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.682 ± 0.142 | 0.285 ± 0.156     | 0.828 ± 0.201 | 0.189 ± 0.180                    |
| logreg: same + LLM scores                                                  | 0.724 ± 0.145 | 0.442 ± 0.080     | 0.769 ± 0.290 | 0.345 ± 0.061                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM guesses, no context |   LLM guesses, 20 lines of context |   llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |   logreg: same + LLM scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|--------------------------:|-----------------------------------:|-----------------------------------------------------------------------------:|----------------------------:|
| Password        | secret (recall)        | 1263 |                       0.08 |                             0.22 |                      0.21 |                               1    |                                                                         0.55 |                        0.51 |
| Password        | non-secret (flag rate) | 1518 |                       0    |                             0.06 |                      0.16 |                               0.99 |                                                                         0.09 |                        0.19 |
| Key             | secret (recall)        |  267 |                       0.54 |                             0.89 |                      0.95 |                               0.99 |                                                                         0.82 |                        0.93 |
| Key             | non-secret (flag rate) | 1490 |                       0.01 |                             0.12 |                      0.28 |                               0.98 |                                                                         0.18 |                        0.28 |
| UUID            | secret (recall)        | 1086 |                       0.01 |                             0.99 |                      1    |                               0.98 |                                                                         0.77 |                        0.97 |
| UUID            | non-secret (flag rate) |   67 |                       0.01 |                             0.09 |                      0.09 |                               1    |                                                                         0.03 |                        0.88 |
| Auth            | secret (recall)        |  344 |                       0.3  |                             0.86 |                      0.88 |                               0.99 |                                                                         0.75 |                        0.85 |
| Auth            | non-secret (flag rate) |  505 |                       0.02 |                             0.08 |                      0.17 |                               0.92 |                                                                         0.19 |                        0.26 |
| Token           | secret (recall)        |  226 |                       0.67 |                             0.79 |                      0.91 |                               1    |                                                                         0.8  |                        0.92 |
| Token           | non-secret (flag rate) |  436 |                       0.01 |                             0.07 |                      0.05 |                               0.98 |                                                                         0.25 |                        0.23 |
| Secret          | secret (recall)        |  278 |                       0.63 |                             0.75 |                      0.86 |                               0.99 |                                                                         0.8  |                        0.89 |
| Secret          | non-secret (flag rate) |  232 |                       0    |                             0.02 |                      0.09 |                               1    |                                                                         0.07 |                        0.07 |
| API             | secret (recall)        |  138 |                       0.12 |                             0.2  |                      0.89 |                               1    |                                                                         0.91 |                        0.96 |
| API             | non-secret (flag rate) |  285 |                       0    |                             0.19 |                      0.18 |                               0.99 |                                                                         0.15 |                        0.35 |
| URL Credentials | secret (recall)        |   74 |                       0    |                             0.36 |                      0.09 |                               0.85 |                                                                         0.22 |                        0.38 |
| URL Credentials | non-secret (flag rate) |   82 |                       0    |                             0    |                      0.02 |                               0.85 |                                                                         0.09 |                        0.22 |
| NTLM Token      | secret (recall)        |  117 |                       0    |                             1    |                      1    |                               1    |                                                                         0.91 |                        1    |
| Nonce           | secret (recall)        |   75 |                       0    |                             0.87 |                      0.91 |                               1    |                                                                         0.8  |                        0.93 |
| Nonce           | non-secret (flag rate) |   25 |                       0    |                             0    |                      0.04 |                               0.96 |                                                                         0.32 |                        0.28 |
