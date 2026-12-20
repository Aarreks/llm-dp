# creddata_original.csv: 26637 candidates (50.4% secrets), 327 repos

Mean ± std over 10 splits with train and test repos disjoint. Thresholds and regressions are fit on the train half for F1; Gitleaks and the shipped scanner use their fixed thresholds. LLM guesses = -log10 P(value | context) under Qwen/Qwen2.5-0.5B. precision@6% reweights to a 6% positive rate. Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (2406 of 13438). 207 values longer than 300 chars were dropped.

ROC-AUC gap, shipped scanner minus token efficiency + word filter, all rows, repos resampled: -0.093 (95% interval -0.251 to +0.098).

|                                                                            | precision     | recall        | F1            | ROC-AUC       | PR-AUC        | FPR@95R       | precision@6%   |   ms/cand |
|:---------------------------------------------------------------------------|:--------------|:--------------|:--------------|:--------------|:--------------|:--------------|:---------------|----------:|
| Gitleaks generic-api-key                                                   | 0.933 ± 0.047 | 0.271 ± 0.193 | 0.394 ± 0.216 | 0.653 ± 0.097 | 0.620 ± 0.133 | 1.000 ± 0.000 | 0.573 ± 0.188  |     0.221 |
| Shannon entropy                                                            | 0.530 ± 0.074 | 0.883 ± 0.093 | 0.657 ± 0.066 | 0.607 ± 0.052 | 0.574 ± 0.060 | 0.758 ± 0.095 | 0.074 ± 0.007  |     0.004 |
| token efficiency (cl100k)                                                  | 0.748 ± 0.107 | 0.692 ± 0.082 | 0.710 ± 0.049 | 0.744 ± 0.035 | 0.685 ± 0.070 | 0.896 ± 0.038 | 0.192 ± 0.067  |     0.006 |
| token efficiency + word filter                                             | 0.815 ± 0.116 | 0.661 ± 0.085 | 0.720 ± 0.049 | 0.762 ± 0.040 | 0.728 ± 0.072 | 1.000 ± 0.000 | 0.276 ± 0.101  |     0.025 |
| number of tokens (cl100k)                                                  | 0.693 ± 0.185 | 0.595 ± 0.149 | 0.616 ± 0.093 | 0.733 ± 0.045 | 0.722 ± 0.073 | 0.894 ± 0.076 | 0.174 ± 0.087  |     0.006 |
| LLM guesses, no context                                                    | 0.728 ± 0.068 | 0.695 ± 0.096 | 0.706 ± 0.058 | 0.747 ± 0.028 | 0.757 ± 0.053 | 0.852 ± 0.047 | 0.170 ± 0.065  |     4.103 |
| LLM guesses, own line as context                                           | 0.760 ± 0.053 | 0.704 ± 0.096 | 0.726 ± 0.050 | 0.801 ± 0.045 | 0.793 ± 0.056 | 0.719 ± 0.150 | 0.196 ± 0.080  |     4.103 |
| LLM guesses, 20 lines of context                                           | 0.523 ± 0.105 | 0.875 ± 0.240 | 0.620 ± 0.058 | 0.693 ± 0.088 | 0.733 ± 0.034 | 0.853 ± 0.128 | 0.075 ± 0.020  |    18.578 |
| LLM randomness, 20 lines (cost per char / random)                          | 0.467 ± 0.050 | 0.953 ± 0.092 | 0.622 ± 0.036 | 0.639 ± 0.085 | 0.588 ± 0.045 | 0.866 ± 0.129 | 0.058 ± 0.005  |    18.578 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.795 ± 0.039 | 0.515 ± 0.073 | 0.620 ± 0.050 | 0.697 ± 0.077 | 0.742 ± 0.028 | 0.851 ± 0.126 | 0.219 ± 0.032  |    18.578 |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.655 ± 0.097 | 0.676 ± 0.080 | 0.658 ± 0.047 | 0.720 ± 0.047 | 0.707 ± 0.053 | 0.810 ± 0.080 | 0.127 ± 0.043  |     0.025 |
| logreg: same + LLM scores                                                  | 0.676 ± 0.099 | 0.676 ± 0.095 | 0.666 ± 0.065 | 0.743 ± 0.047 | 0.756 ± 0.037 | 0.831 ± 0.071 | 0.136 ± 0.037  |    18.603 |

## Recall by slice

|                                                                            | recall        | recall Password   | recall Key    | recall, human-shaped passwords   |
|:---------------------------------------------------------------------------|:--------------|:------------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                                                   | 0.271 ± 0.193 | 0.048 ± 0.016     | 0.683 ± 0.170 | 0.009 ± 0.005                    |
| Shannon entropy                                                            | 0.883 ± 0.093 | 0.649 ± 0.189     | 0.969 ± 0.044 | 0.616 ± 0.186                    |
| token efficiency (cl100k)                                                  | 0.692 ± 0.082 | 0.239 ± 0.058     | 0.855 ± 0.058 | 0.101 ± 0.059                    |
| token efficiency + word filter                                             | 0.661 ± 0.085 | 0.138 ± 0.027     | 0.857 ± 0.055 | 0.061 ± 0.032                    |
| number of tokens (cl100k)                                                  | 0.595 ± 0.149 | 0.138 ± 0.235     | 0.753 ± 0.102 | 0.076 ± 0.227                    |
| LLM guesses, no context                                                    | 0.695 ± 0.096 | 0.124 ± 0.033     | 0.906 ± 0.063 | 0.047 ± 0.026                    |
| LLM guesses, own line as context                                           | 0.704 ± 0.096 | 0.164 ± 0.038     | 0.908 ± 0.062 | 0.073 ± 0.039                    |
| LLM guesses, 20 lines of context                                           | 0.875 ± 0.240 | 0.853 ± 0.296     | 0.838 ± 0.332 | 0.824 ± 0.333                    |
| LLM randomness, 20 lines (cost per char / random)                          | 0.953 ± 0.092 | 0.996 ± 0.006     | 0.909 ± 0.184 | 0.991 ± 0.014                    |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.515 ± 0.073 | 0.297 ± 0.018     | 0.555 ± 0.242 | 0.197 ± 0.021                    |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.676 ± 0.080 | 0.205 ± 0.050     | 0.842 ± 0.093 | 0.096 ± 0.057                    |
| logreg: same + LLM scores                                                  | 0.676 ± 0.095 | 0.259 ± 0.070     | 0.780 ± 0.213 | 0.135 ± 0.066                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM guesses, no context |   LLM guesses, 20 lines of context |   llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |   logreg: same + LLM scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|--------------------------:|-----------------------------------:|-----------------------------------------------------------------------------:|----------------------------:|
| Password        | secret (recall)        | 1396 |                       0.06 |                             0.14 |                      0.11 |                               0.99 |                                                                         0.31 |                        0.32 |
| Password        | non-secret (flag rate) | 1761 |                       0    |                             0.05 |                      0.16 |                               0.99 |                                                                         0.09 |                        0.24 |
| Key             | secret (recall)        |  322 |                       0.53 |                             0.88 |                      0.9  |                               1    |                                                                         0.81 |                        0.92 |
| Key             | non-secret (flag rate) | 1459 |                       0.01 |                             0.12 |                      0.27 |                               0.98 |                                                                         0.18 |                        0.26 |
| UUID            | secret (recall)        |  906 |                       0.01 |                             0.99 |                      1    |                               0.98 |                                                                         0.72 |                        0.96 |
| UUID            | non-secret (flag rate) |   72 |                       0.01 |                             0.17 |                      0.17 |                               1    |                                                                         0.04 |                        0.76 |
| Auth            | secret (recall)        |  281 |                       0.2  |                             0.82 |                      0.72 |                               0.99 |                                                                         0.54 |                        0.78 |
| Auth            | non-secret (flag rate) |  581 |                       0.01 |                             0.06 |                      0.21 |                               0.94 |                                                                         0.17 |                        0.3  |
| Token           | secret (recall)        |  193 |                       0.53 |                             0.74 |                      0.76 |                               0.99 |                                                                         0.68 |                        0.92 |
| Token           | non-secret (flag rate) |  452 |                       0.02 |                             0.08 |                      0.11 |                               0.98 |                                                                         0.26 |                        0.21 |
| Secret          | secret (recall)        |  285 |                       0.61 |                             0.74 |                      0.74 |                               1    |                                                                         0.66 |                        0.85 |
| Secret          | non-secret (flag rate) |  210 |                       0.01 |                             0.03 |                      0.1  |                               1    |                                                                         0.1  |                        0.13 |
| API             | secret (recall)        |   40 |                       0.35 |                             0.72 |                      0.72 |                               1    |                                                                         0.6  |                        0.62 |
| API             | non-secret (flag rate) |  281 |                       0    |                             0.19 |                      0.21 |                               0.99 |                                                                         0.14 |                        0.36 |
| URL Credentials | secret (recall)        |  114 |                       0    |                             0.03 |                      0.05 |                               0.84 |                                                                         0.04 |                        0.11 |
| URL Credentials | non-secret (flag rate) |  102 |                       0    |                             0    |                      0.01 |                               0.82 |                                                                         0.07 |                        0.2  |
| NTLM Token      | secret (recall)        |  117 |                       0    |                             1    |                      1    |                               1    |                                                                         0.85 |                        1    |
| Credential      | non-secret (flag rate) |  104 |                       0    |                             0.02 |                      0.22 |                               0.99 |                                                                         0.18 |                        0.25 |
