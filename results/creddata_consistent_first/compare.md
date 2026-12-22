# creddata_consistent_first.csv: 26510 candidates (50.7% secrets), 327 repos

Mean ± std over 10 splits with train and test repos disjoint. Thresholds and regressions are fit on the train half for F1; Gitleaks and the shipped scanner use their fixed thresholds. LLM guesses = -log10 P(value | context) under Qwen/Qwen2.5-0.5B. precision@6% reweights to a 6% positive rate. Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (2406 of 13438). 208 values longer than 300 chars were dropped.

ROC-AUC gap, shipped scanner minus token efficiency + word filter, all rows, repos resampled: +0.092 (95% interval +0.065 to +0.119).

|                                                                            | precision     | recall        | F1            | ROC-AUC       | PR-AUC        | FPR@95R       | precision@6%   |   ms/cand |
|:---------------------------------------------------------------------------|:--------------|:--------------|:--------------|:--------------|:--------------|:--------------|:---------------|----------:|
| Gitleaks generic-api-key                                                   | 0.928 ± 0.057 | 0.276 ± 0.171 | 0.406 ± 0.192 | 0.652 ± 0.090 | 0.622 ± 0.125 | 1.000 ± 0.000 | 0.558 ± 0.189  |     0.193 |
| Shannon entropy                                                            | 0.558 ± 0.087 | 0.855 ± 0.111 | 0.667 ± 0.064 | 0.646 ± 0.062 | 0.608 ± 0.074 | 0.731 ± 0.082 | 0.083 ± 0.012  |     0.004 |
| token efficiency (cl100k)                                                  | 0.741 ± 0.114 | 0.862 ± 0.069 | 0.787 ± 0.043 | 0.875 ± 0.011 | 0.763 ± 0.044 | 0.410 ± 0.136 | 0.186 ± 0.058  |     0.006 |
| token efficiency + word filter                                             | 0.794 ± 0.131 | 0.828 ± 0.067 | 0.800 ± 0.046 | 0.887 ± 0.012 | 0.812 ± 0.044 | 0.458 ± 0.314 | 0.262 ± 0.111  |     0.028 |
| number of tokens (cl100k)                                                  | 0.720 ± 0.182 | 0.718 ± 0.209 | 0.673 ± 0.054 | 0.795 ± 0.047 | 0.758 ± 0.068 | 0.600 ± 0.109 | 0.198 ± 0.101  |     0.006 |
| LLM guesses, no context                                                    | 0.691 ± 0.094 | 0.859 ± 0.066 | 0.759 ± 0.045 | 0.861 ± 0.023 | 0.835 ± 0.023 | 0.459 ± 0.126 | 0.145 ± 0.042  |     3.396 |
| LLM guesses, own line as context                                           | 0.776 ± 0.028 | 0.948 ± 0.021 | 0.853 ± 0.014 | 0.909 ± 0.028 | 0.875 ± 0.021 | 0.240 ± 0.108 | 0.203 ± 0.063  |     3.396 |
| LLM guesses, 20 lines of context                                           | 0.866 ± 0.044 | 0.957 ± 0.014 | 0.909 ± 0.026 | 0.957 ± 0.014 | 0.927 ± 0.028 | 0.103 ± 0.027 | 0.333 ± 0.085  |    18.481 |
| LLM randomness, 20 lines (cost per char / random)                          | 0.818 ± 0.047 | 0.955 ± 0.023 | 0.881 ± 0.030 | 0.897 ± 0.023 | 0.791 ± 0.039 | 0.171 ± 0.033 | 0.250 ± 0.047  |    18.481 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.848 ± 0.039 | 0.991 ± 0.003 | 0.913 ± 0.023 | 0.979 ± 0.005 | 0.967 ± 0.009 | 0.040 ± 0.007 | 0.291 ± 0.047  |    18.481 |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.728 ± 0.116 | 0.803 ± 0.101 | 0.756 ± 0.089 | 0.847 ± 0.042 | 0.765 ± 0.037 | 0.377 ± 0.156 | 0.176 ± 0.067  |     0.028 |
| logreg: same + LLM scores                                                  | 0.922 ± 0.031 | 0.965 ± 0.014 | 0.943 ± 0.016 | 0.971 ± 0.009 | 0.938 ± 0.022 | 0.049 ± 0.013 | 0.477 ± 0.097  |    18.509 |

## Recall by slice

|                                                                            | recall        | recall Password   | recall Key    | recall, human-shaped passwords   |
|:---------------------------------------------------------------------------|:--------------|:------------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                                                   | 0.276 ± 0.171 | 0.053 ± 0.013     | 0.681 ± 0.139 | 0.008 ± 0.005                    |
| Shannon entropy                                                            | 0.855 ± 0.111 | 0.574 ± 0.262     | 0.967 ± 0.044 | 0.531 ± 0.277                    |
| token efficiency (cl100k)                                                  | 0.862 ± 0.069 | 0.734 ± 0.115     | 0.913 ± 0.051 | 0.703 ± 0.146                    |
| token efficiency + word filter                                             | 0.828 ± 0.067 | 0.642 ± 0.111     | 0.912 ± 0.050 | 0.652 ± 0.134                    |
| number of tokens (cl100k)                                                  | 0.718 ± 0.209 | 0.360 ± 0.401     | 0.842 ± 0.141 | 0.329 ± 0.405                    |
| LLM guesses, no context                                                    | 0.859 ± 0.066 | 0.539 ± 0.171     | 0.977 ± 0.019 | 0.500 ± 0.187                    |
| LLM guesses, own line as context                                           | 0.948 ± 0.021 | 0.844 ± 0.053     | 0.988 ± 0.011 | 0.815 ± 0.058                    |
| LLM guesses, 20 lines of context                                           | 0.957 ± 0.014 | 0.873 ± 0.057     | 0.989 ± 0.011 | 0.849 ± 0.065                    |
| LLM randomness, 20 lines (cost per char / random)                          | 0.955 ± 0.023 | 0.980 ± 0.005     | 0.975 ± 0.014 | 0.967 ± 0.014                    |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.991 ± 0.003 | 0.983 ± 0.005     | 0.986 ± 0.010 | 0.980 ± 0.003                    |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.803 ± 0.101 | 0.679 ± 0.109     | 0.884 ± 0.154 | 0.664 ± 0.110                    |
| logreg: same + LLM scores                                                  | 0.965 ± 0.014 | 0.934 ± 0.030     | 0.983 ± 0.011 | 0.937 ± 0.024                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM guesses, no context |   LLM guesses, 20 lines of context |   llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |   logreg: same + LLM scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|--------------------------:|-----------------------------------:|-----------------------------------------------------------------------------:|----------------------------:|
| Password        | secret (recall)        | 1263 |                       0.06 |                             0.61 |                      0.43 |                               0.9  |                                                                         0.99 |                        0.94 |
| Password        | non-secret (flag rate) | 1502 |                       0    |                             0.06 |                      0.18 |                               0.14 |                                                                         0.14 |                        0.04 |
| Key             | secret (recall)        |  267 |                       0.52 |                             0.92 |                      0.97 |                               0.98 |                                                                         0.98 |                        0.98 |
| Key             | non-secret (flag rate) | 1490 |                       0.01 |                             0.12 |                      0.29 |                               0.18 |                                                                         0.23 |                        0.07 |
| UUID            | secret (recall)        | 1086 |                       0.01 |                             0.99 |                      1    |                               0.99 |                                                                         0.99 |                        0.99 |
| UUID            | non-secret (flag rate) |   67 |                       0.01 |                             0.09 |                      0.09 |                               0.04 |                                                                         0.03 |                        0.01 |
| Auth            | secret (recall)        |  344 |                       0.3  |                             0.9  |                      0.9  |                               1    |                                                                         1    |                        0.94 |
| Auth            | non-secret (flag rate) |  505 |                       0.02 |                             0.08 |                      0.18 |                               0.19 |                                                                         0.25 |                        0.11 |
| Token           | secret (recall)        |  226 |                       0.61 |                             0.81 |                      0.94 |                               1    |                                                                         0.99 |                        0.96 |
| Token           | non-secret (flag rate) |  436 |                       0.01 |                             0.07 |                      0.06 |                               0.11 |                                                                         0.32 |                        0.14 |
| Secret          | secret (recall)        |  278 |                       0.6  |                             0.84 |                      0.9  |                               0.97 |                                                                         1    |                        0.97 |
| Secret          | non-secret (flag rate) |  229 |                       0.01 |                             0.02 |                      0.1  |                               0.08 |                                                                         0.09 |                        0.03 |
| API             | secret (recall)        |  138 |                       0.12 |                             0.2  |                      0.93 |                               0.99 |                                                                         1    |                        1    |
| API             | non-secret (flag rate) |  285 |                       0    |                             0.19 |                      0.19 |                               0.19 |                                                                         0.21 |                        0.12 |
| URL Credentials | secret (recall)        |   74 |                       0    |                             0.62 |                      0.42 |                               0.68 |                                                                         0.89 |                        0.88 |
| URL Credentials | non-secret (flag rate) |   75 |                       0    |                             0    |                      0.03 |                               0.03 |                                                                         0.11 |                        0    |
| NTLM Token      | secret (recall)        |  117 |                       0    |                             1    |                      1    |                               1    |                                                                         1    |                        1    |
| Nonce           | secret (recall)        |   75 |                       0.09 |                             0.89 |                      0.91 |                               0.99 |                                                                         0.99 |                        0.89 |
| Nonce           | non-secret (flag rate) |   25 |                       0    |                             0    |                      0.04 |                               0.28 |                                                                         0.28 |                        0    |
