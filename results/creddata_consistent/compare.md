# creddata_consistent.csv: 26510 candidates (50.7% secrets), 327 repos

Mean ± std over 10 splits with train and test repos disjoint. Thresholds and regressions are fit on the train half for F1; Gitleaks and the shipped scanner use their fixed thresholds. LLM guesses = -log10 P(value | context) under Qwen/Qwen2.5-0.5B. precision@6% reweights to a 6% positive rate. Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (2406 of 13438). 208 values longer than 300 chars were dropped.

ROC-AUC gap, shipped scanner minus token efficiency + word filter, all rows, repos resampled: -0.132 (95% interval -0.275 to +0.022).

|                                                                            | precision     | recall        | F1            | ROC-AUC       | PR-AUC        | FPR@95R       | precision@6%   |   ms/cand |
|:---------------------------------------------------------------------------|:--------------|:--------------|:--------------|:--------------|:--------------|:--------------|:---------------|----------:|
| Gitleaks generic-api-key                                                   | 0.940 ± 0.042 | 0.279 ± 0.175 | 0.409 ± 0.195 | 0.657 ± 0.091 | 0.627 ± 0.126 | 1.000 ± 0.000 | 0.590 ± 0.168  |     0.226 |
| Shannon entropy                                                            | 0.558 ± 0.087 | 0.855 ± 0.111 | 0.667 ± 0.064 | 0.646 ± 0.062 | 0.608 ± 0.074 | 0.731 ± 0.082 | 0.083 ± 0.012  |     0.004 |
| token efficiency (cl100k)                                                  | 0.741 ± 0.114 | 0.862 ± 0.069 | 0.787 ± 0.043 | 0.875 ± 0.011 | 0.763 ± 0.044 | 0.410 ± 0.136 | 0.186 ± 0.058  |     0.007 |
| token efficiency + word filter                                             | 0.794 ± 0.131 | 0.828 ± 0.067 | 0.800 ± 0.046 | 0.887 ± 0.012 | 0.812 ± 0.044 | 0.458 ± 0.314 | 0.262 ± 0.111  |     0.028 |
| number of tokens (cl100k)                                                  | 0.720 ± 0.182 | 0.718 ± 0.209 | 0.673 ± 0.054 | 0.795 ± 0.047 | 0.758 ± 0.068 | 0.600 ± 0.109 | 0.198 ± 0.101  |     0.007 |
| LLM guesses, no context                                                    | 0.698 ± 0.089 | 0.851 ± 0.065 | 0.761 ± 0.045 | 0.861 ± 0.022 | 0.834 ± 0.023 | 0.456 ± 0.125 | 0.147 ± 0.040  |     4.732 |
| LLM guesses, own line as context                                           | 0.776 ± 0.032 | 0.937 ± 0.027 | 0.848 ± 0.014 | 0.904 ± 0.026 | 0.873 ± 0.022 | 0.250 ± 0.118 | 0.204 ± 0.066  |     4.732 |
| LLM guesses, 20 lines of context                                           | 0.589 ± 0.189 | 0.848 ± 0.229 | 0.641 ± 0.017 | 0.772 ± 0.086 | 0.808 ± 0.026 | 0.844 ± 0.127 | 0.127 ± 0.110  |    20.134 |
| LLM randomness, 20 lines (cost per char / random)                          | 0.564 ± 0.191 | 0.850 ± 0.235 | 0.622 ± 0.036 | 0.725 ± 0.095 | 0.703 ± 0.016 | 0.865 ± 0.127 | 0.106 ± 0.077  |    20.134 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.841 ± 0.025 | 0.691 ± 0.110 | 0.753 ± 0.064 | 0.793 ± 0.089 | 0.842 ± 0.035 | 0.777 ± 0.109 | 0.275 ± 0.042  |    20.134 |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.724 ± 0.115 | 0.802 ± 0.120 | 0.752 ± 0.098 | 0.849 ± 0.046 | 0.775 ± 0.031 | 0.373 ± 0.149 | 0.174 ± 0.070  |     0.028 |
| logreg: same + LLM scores                                                  | 0.791 ± 0.114 | 0.834 ± 0.168 | 0.793 ± 0.093 | 0.900 ± 0.033 | 0.855 ± 0.033 | 0.287 ± 0.116 | 0.242 ± 0.081  |    20.162 |

## Recall by slice

|                                                                            | recall        | recall Password   | recall Key    | recall, human-shaped passwords   |
|:---------------------------------------------------------------------------|:--------------|:------------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                                                   | 0.279 ± 0.175 | 0.063 ± 0.018     | 0.699 ± 0.149 | 0.009 ± 0.005                    |
| Shannon entropy                                                            | 0.855 ± 0.111 | 0.574 ± 0.262     | 0.967 ± 0.044 | 0.531 ± 0.277                    |
| token efficiency (cl100k)                                                  | 0.862 ± 0.069 | 0.734 ± 0.115     | 0.913 ± 0.051 | 0.703 ± 0.146                    |
| token efficiency + word filter                                             | 0.828 ± 0.067 | 0.642 ± 0.111     | 0.912 ± 0.050 | 0.652 ± 0.134                    |
| number of tokens (cl100k)                                                  | 0.718 ± 0.209 | 0.360 ± 0.401     | 0.842 ± 0.141 | 0.329 ± 0.405                    |
| LLM guesses, no context                                                    | 0.851 ± 0.065 | 0.510 ± 0.155     | 0.971 ± 0.023 | 0.466 ± 0.171                    |
| LLM guesses, own line as context                                           | 0.937 ± 0.027 | 0.821 ± 0.066     | 0.987 ± 0.012 | 0.785 ± 0.071                    |
| LLM guesses, 20 lines of context                                           | 0.848 ± 0.229 | 0.882 ± 0.187     | 0.764 ± 0.373 | 0.868 ± 0.203                    |
| LLM randomness, 20 lines (cost per char / random)                          | 0.850 ± 0.235 | 0.909 ± 0.146     | 0.763 ± 0.377 | 0.897 ± 0.162                    |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.691 ± 0.110 | 0.708 ± 0.028     | 0.622 ± 0.277 | 0.683 ± 0.028                    |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.802 ± 0.120 | 0.678 ± 0.119     | 0.866 ± 0.195 | 0.676 ± 0.127                    |
| logreg: same + LLM scores                                                  | 0.834 ± 0.168 | 0.787 ± 0.067     | 0.819 ± 0.305 | 0.795 ± 0.059                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM guesses, no context |   LLM guesses, 20 lines of context |   llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |   logreg: same + LLM scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|--------------------------:|-----------------------------------:|-----------------------------------------------------------------------------:|----------------------------:|
| Password        | secret (recall)        | 1263 |                       0.08 |                             0.61 |                      0.41 |                               0.99 |                                                                         0.74 |                        0.85 |
| Password        | non-secret (flag rate) | 1502 |                       0    |                             0.06 |                      0.17 |                               0.99 |                                                                         0.09 |                        0.1  |
| Key             | secret (recall)        |  267 |                       0.55 |                             0.92 |                      0.96 |                               0.99 |                                                                         0.84 |                        0.97 |
| Key             | non-secret (flag rate) | 1490 |                       0.01 |                             0.12 |                      0.29 |                               0.98 |                                                                         0.18 |                        0.19 |
| UUID            | secret (recall)        | 1086 |                       0.01 |                             0.99 |                      1    |                               0.98 |                                                                         0.77 |                        0.98 |
| UUID            | non-secret (flag rate) |   67 |                       0.01 |                             0.09 |                      0.09 |                               1    |                                                                         0.03 |                        0.82 |
| Auth            | secret (recall)        |  344 |                       0.3  |                             0.9  |                      0.9  |                               0.99 |                                                                         0.76 |                        0.94 |
| Auth            | non-secret (flag rate) |  505 |                       0.02 |                             0.08 |                      0.18 |                               0.92 |                                                                         0.19 |                        0.14 |
| Token           | secret (recall)        |  226 |                       0.66 |                             0.81 |                      0.94 |                               1    |                                                                         0.81 |                        0.93 |
| Token           | non-secret (flag rate) |  436 |                       0.01 |                             0.07 |                      0.05 |                               0.98 |                                                                         0.25 |                        0.18 |
| Secret          | secret (recall)        |  278 |                       0.64 |                             0.84 |                      0.9  |                               0.99 |                                                                         0.82 |                        0.94 |
| Secret          | non-secret (flag rate) |  229 |                       0    |                             0.02 |                      0.09 |                               1    |                                                                         0.07 |                        0.04 |
| API             | secret (recall)        |  138 |                       0.12 |                             0.2  |                      0.93 |                               1    |                                                                         0.93 |                        0.97 |
| API             | non-secret (flag rate) |  285 |                       0    |                             0.19 |                      0.19 |                               0.99 |                                                                         0.15 |                        0.22 |
| URL Credentials | secret (recall)        |   74 |                       0    |                             0.62 |                      0.43 |                               0.95 |                                                                         0.55 |                        0.76 |
| URL Credentials | non-secret (flag rate) |   75 |                       0    |                             0    |                      0.03 |                               0.88 |                                                                         0.09 |                        0.11 |
| NTLM Token      | secret (recall)        |  117 |                       0    |                             1    |                      1    |                               1    |                                                                         0.91 |                        1    |
| Nonce           | secret (recall)        |   75 |                       0    |                             0.89 |                      0.91 |                               1    |                                                                         0.8  |                        0.96 |
| Nonce           | non-secret (flag rate) |   25 |                       0    |                             0    |                      0.04 |                               0.96 |                                                                         0.32 |                        0.24 |
