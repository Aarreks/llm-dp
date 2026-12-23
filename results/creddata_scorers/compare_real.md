# creddata_original_first.csv: 26637 candidates (50.4% secrets), 327 repos

Mean ± std over 10 splits with train and test repos disjoint. Thresholds and regressions are fit on the train half for F1; Gitleaks and the shipped scanner use their fixed thresholds. LLM guesses = -log10 P(value | context) under Qwen/Qwen2.5-0.5B. precision@6% reweights to a 6% positive rate. Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (2406 of 13438). 207 values longer than 300 chars were dropped.

ROC-AUC gap, shipped scanner minus token efficiency + word filter, all rows, repos resampled: +0.106 (95% interval +0.038 to +0.163).

|                                                                            | precision     | recall        | F1            | ROC-AUC       | PR-AUC        | FPR@95R       | precision@6%   |   ms/cand |
|:---------------------------------------------------------------------------|:--------------|:--------------|:--------------|:--------------|:--------------|:--------------|:---------------|----------:|
| Gitleaks generic-api-key                                                   | 0.920 ± 0.063 | 0.273 ± 0.187 | 0.397 ± 0.209 | 0.648 ± 0.095 | 0.615 ± 0.132 | 1.000 ± 0.000 | 0.540 ± 0.206  |     0.193 |
| Shannon entropy                                                            | 0.530 ± 0.074 | 0.883 ± 0.093 | 0.657 ± 0.066 | 0.607 ± 0.052 | 0.574 ± 0.060 | 0.758 ± 0.095 | 0.074 ± 0.007  |     0.004 |
| token efficiency (cl100k)                                                  | 0.748 ± 0.107 | 0.692 ± 0.082 | 0.710 ± 0.049 | 0.744 ± 0.035 | 0.685 ± 0.070 | 0.896 ± 0.038 | 0.192 ± 0.067  |     0.006 |
| token efficiency + word filter                                             | 0.815 ± 0.116 | 0.661 ± 0.085 | 0.720 ± 0.049 | 0.762 ± 0.040 | 0.728 ± 0.072 | 1.000 ± 0.000 | 0.276 ± 0.101  |     0.026 |
| number of tokens (cl100k)                                                  | 0.693 ± 0.185 | 0.595 ± 0.149 | 0.616 ± 0.093 | 0.733 ± 0.045 | 0.722 ± 0.073 | 0.894 ± 0.076 | 0.174 ± 0.087  |     0.006 |
| LLM guesses, no context                                                    | 0.728 ± 0.075 | 0.696 ± 0.095 | 0.706 ± 0.059 | 0.747 ± 0.027 | 0.757 ± 0.053 | 0.850 ± 0.055 | 0.170 ± 0.063  |     3.406 |
| LLM guesses, own line as context                                           | 0.751 ± 0.057 | 0.711 ± 0.098 | 0.726 ± 0.049 | 0.798 ± 0.043 | 0.791 ± 0.055 | 0.721 ± 0.150 | 0.190 ± 0.080  |     3.406 |
| LLM guesses, 20 lines of context                                           | 0.812 ± 0.054 | 0.726 ± 0.092 | 0.764 ± 0.066 | 0.839 ± 0.046 | 0.834 ± 0.064 | 0.732 ± 0.061 | 0.246 ± 0.064  |    18.112 |
| LLM randomness, 20 lines (cost per char / random)                          | 0.658 ± 0.071 | 0.868 ± 0.056 | 0.748 ± 0.061 | 0.781 ± 0.067 | 0.652 ± 0.097 | 0.562 ± 0.114 | 0.123 ± 0.024  |    18.112 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.804 ± 0.061 | 0.762 ± 0.070 | 0.782 ± 0.065 | 0.853 ± 0.049 | 0.846 ± 0.062 | 0.694 ± 0.218 | 0.237 ± 0.047  |    18.112 |
| llmdp-scan with both cutoffs tuned on the train half                       | 0.837 ± 0.039 | 0.725 ± 0.096 | 0.775 ± 0.067 | 0.800 ± 0.043 | 0.736 ± 0.072 | 1.000 ± 0.000 | 0.275 ± 0.046  |    18.112 |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.623 ± 0.113 | 0.689 ± 0.110 | 0.645 ± 0.068 | 0.710 ± 0.042 | 0.692 ± 0.064 | 0.845 ± 0.060 | 0.113 ± 0.044  |     0.026 |
| logreg: same + LLM scores                                                  | 0.788 ± 0.056 | 0.718 ± 0.108 | 0.746 ± 0.056 | 0.845 ± 0.039 | 0.835 ± 0.055 | 0.621 ± 0.166 | 0.219 ± 0.062  |    18.138 |

## Recall by slice

|                                                                            | recall        | recall Password   | recall Key    | recall, human-shaped passwords   |
|:---------------------------------------------------------------------------|:--------------|:------------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                                                   | 0.273 ± 0.187 | 0.053 ± 0.019     | 0.658 ± 0.164 | 0.009 ± 0.005                    |
| Shannon entropy                                                            | 0.883 ± 0.093 | 0.649 ± 0.189     | 0.969 ± 0.044 | 0.616 ± 0.186                    |
| token efficiency (cl100k)                                                  | 0.692 ± 0.082 | 0.239 ± 0.058     | 0.855 ± 0.058 | 0.101 ± 0.059                    |
| token efficiency + word filter                                             | 0.661 ± 0.085 | 0.138 ± 0.027     | 0.857 ± 0.055 | 0.061 ± 0.032                    |
| number of tokens (cl100k)                                                  | 0.595 ± 0.149 | 0.138 ± 0.235     | 0.753 ± 0.102 | 0.076 ± 0.227                    |
| LLM guesses, no context                                                    | 0.696 ± 0.095 | 0.127 ± 0.045     | 0.906 ± 0.065 | 0.051 ± 0.036                    |
| LLM guesses, own line as context                                           | 0.711 ± 0.098 | 0.185 ± 0.057     | 0.911 ± 0.058 | 0.092 ± 0.044                    |
| LLM guesses, 20 lines of context                                           | 0.726 ± 0.092 | 0.240 ± 0.060     | 0.900 ± 0.063 | 0.139 ± 0.050                    |
| LLM randomness, 20 lines (cost per char / random)                          | 0.868 ± 0.056 | 0.771 ± 0.089     | 0.907 ± 0.061 | 0.687 ± 0.102                    |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.762 ± 0.070 | 0.418 ± 0.025     | 0.898 ± 0.063 | 0.303 ± 0.034                    |
| llmdp-scan with both cutoffs tuned on the train half                       | 0.725 ± 0.096 | 0.282 ± 0.070     | 0.894 ± 0.067 | 0.173 ± 0.061                    |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.689 ± 0.110 | 0.250 ± 0.158     | 0.855 ± 0.098 | 0.136 ± 0.167                    |
| logreg: same + LLM scores                                                  | 0.718 ± 0.108 | 0.272 ± 0.113     | 0.893 ± 0.067 | 0.172 ± 0.112                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM guesses, no context |   LLM guesses, 20 lines of context |   llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |   logreg: same + LLM scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|--------------------------:|-----------------------------------:|-----------------------------------------------------------------------------:|----------------------------:|
| Password        | secret (recall)        | 1396 |                       0.06 |                             0.14 |                      0.11 |                               0.21 |                                                                         0.44 |                        0.26 |
| Password        | non-secret (flag rate) | 1761 |                       0    |                             0.05 |                      0.16 |                               0.12 |                                                                         0.14 |                        0.13 |
| Key             | secret (recall)        |  322 |                       0.51 |                             0.88 |                      0.9  |                               0.91 |                                                                         0.91 |                        0.91 |
| Key             | non-secret (flag rate) | 1459 |                       0.01 |                             0.12 |                      0.27 |                               0.16 |                                                                         0.23 |                        0.16 |
| UUID            | secret (recall)        |  906 |                       0.01 |                             0.99 |                      1    |                               0.97 |                                                                         0.96 |                        0.96 |
| UUID            | non-secret (flag rate) |   72 |                       0.01 |                             0.17 |                      0.17 |                               0.1  |                                                                         0.08 |                        0.07 |
| Auth            | secret (recall)        |  281 |                       0.19 |                             0.82 |                      0.72 |                               0.76 |                                                                         0.75 |                        0.72 |
| Auth            | non-secret (flag rate) |  581 |                       0.01 |                             0.06 |                      0.22 |                               0.22 |                                                                         0.21 |                        0.2  |
| Token           | secret (recall)        |  193 |                       0.5  |                             0.74 |                      0.76 |                               0.83 |                                                                         0.82 |                        0.79 |
| Token           | non-secret (flag rate) |  452 |                       0.02 |                             0.08 |                      0.11 |                               0.13 |                                                                         0.33 |                        0.23 |
| Secret          | secret (recall)        |  285 |                       0.59 |                             0.74 |                      0.74 |                               0.86 |                                                                         0.76 |                        0.71 |
| Secret          | non-secret (flag rate) |  210 |                       0.01 |                             0.03 |                      0.1  |                               0.1  |                                                                         0.12 |                        0.09 |
| API             | secret (recall)        |   40 |                       0.35 |                             0.72 |                      0.72 |                               0.72 |                                                                         0.88 |                        0.82 |
| API             | non-secret (flag rate) |  281 |                       0    |                             0.19 |                      0.21 |                               0.2  |                                                                         0.2  |                        0.21 |
| URL Credentials | secret (recall)        |  114 |                       0    |                             0.03 |                      0.05 |                               0.04 |                                                                         0.16 |                        0.11 |
| URL Credentials | non-secret (flag rate) |  102 |                       0    |                             0    |                      0.01 |                               0    |                                                                         0.15 |                        0.15 |
| NTLM Token      | secret (recall)        |  117 |                       0    |                             1    |                      1    |                               1    |                                                                         0.97 |                        1    |
| Credential      | non-secret (flag rate) |  104 |                       0    |                             0.02 |                      0.22 |                               0.11 |                                                                         0.17 |                        0.12 |
