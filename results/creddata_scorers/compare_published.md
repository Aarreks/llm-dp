# creddata.csv: 26637 candidates (50.4% secrets), 327 repos

Mean ± std over 10 splits with train and test repos disjoint. Thresholds and regressions are fit on the train half for F1; Gitleaks and the shipped scanner use their fixed thresholds. LLM guesses = -log10 P(value | context) under Qwen/Qwen2.5-0.5B. precision@6% reweights to a 6% positive rate. Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (2406 of 13438). 209 values longer than 300 chars were dropped.

ROC-AUC gap, shipped scanner minus token efficiency + word filter, all rows, repos resampled: +0.097 (95% interval +0.072 to +0.121).

|                                                                            | precision     | recall        | F1            | ROC-AUC       | PR-AUC        | FPR@95R       | precision@6%   |   ms/cand |
|:---------------------------------------------------------------------------|:--------------|:--------------|:--------------|:--------------|:--------------|:--------------|:---------------|----------:|
| Gitleaks generic-api-key                                                   | 0.940 ± 0.041 | 0.286 ± 0.184 | 0.416 ± 0.203 | 0.660 ± 0.094 | 0.629 ± 0.130 | 1.000 ± 0.000 | 0.595 ± 0.175  |     0.223 |
| Shannon entropy                                                            | 0.557 ± 0.085 | 0.831 ± 0.115 | 0.659 ± 0.065 | 0.632 ± 0.059 | 0.595 ± 0.064 | 0.729 ± 0.089 | 0.083 ± 0.014  |     0.004 |
| token efficiency (cl100k)                                                  | 0.738 ± 0.113 | 0.875 ± 0.059 | 0.792 ± 0.048 | 0.876 ± 0.010 | 0.763 ± 0.046 | 0.419 ± 0.140 | 0.184 ± 0.059  |     0.006 |
| token efficiency + word filter                                             | 0.793 ± 0.132 | 0.831 ± 0.060 | 0.801 ± 0.051 | 0.886 ± 0.013 | 0.814 ± 0.045 | 0.451 ± 0.324 | 0.263 ± 0.116  |     0.029 |
| number of tokens (cl100k)                                                  | 0.706 ± 0.171 | 0.706 ± 0.206 | 0.663 ± 0.061 | 0.786 ± 0.041 | 0.748 ± 0.066 | 0.615 ± 0.109 | 0.179 ± 0.085  |     0.006 |
| LLM guesses, no context                                                    | 0.688 ± 0.082 | 0.851 ± 0.068 | 0.755 ± 0.045 | 0.853 ± 0.027 | 0.826 ± 0.030 | 0.460 ± 0.129 | 0.141 ± 0.036  |     4.284 |
| LLM guesses, own line as context                                           | 0.774 ± 0.036 | 0.950 ± 0.022 | 0.852 ± 0.020 | 0.911 ± 0.031 | 0.873 ± 0.029 | 0.239 ± 0.122 | 0.204 ± 0.068  |     4.284 |
| LLM guesses, 20 lines of context                                           | 0.870 ± 0.043 | 0.963 ± 0.016 | 0.913 ± 0.029 | 0.962 ± 0.014 | 0.932 ± 0.027 | 0.098 ± 0.027 | 0.336 ± 0.066  |    18.858 |
| LLM randomness, 20 lines (cost per char / random)                          | 0.844 ± 0.052 | 0.968 ± 0.013 | 0.901 ± 0.029 | 0.926 ± 0.016 | 0.832 ± 0.040 | 0.129 ± 0.029 | 0.292 ± 0.057  |    18.858 |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.877 ± 0.034 | 0.996 ± 0.002 | 0.933 ± 0.020 | 0.985 ± 0.003 | 0.969 ± 0.009 | 0.035 ± 0.008 | 0.347 ± 0.047  |    18.858 |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.717 ± 0.110 | 0.815 ± 0.101 | 0.755 ± 0.080 | 0.845 ± 0.056 | 0.770 ± 0.030 | 0.369 ± 0.148 | 0.172 ± 0.078  |     0.029 |
| logreg: same + LLM scores                                                  | 0.927 ± 0.028 | 0.982 ± 0.008 | 0.953 ± 0.014 | 0.983 ± 0.003 | 0.961 ± 0.011 | 0.035 ± 0.005 | 0.495 ± 0.075  |    18.887 |

## Recall by slice

|                                                                            | recall        | recall Password   | recall Key    | recall, human-shaped passwords   |
|:---------------------------------------------------------------------------|:--------------|:------------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                                                   | 0.286 ± 0.184 | 0.059 ± 0.012     | 0.715 ± 0.141 | 0.006 ± 0.004                    |
| Shannon entropy                                                            | 0.831 ± 0.115 | 0.523 ± 0.242     | 0.958 ± 0.044 | 0.474 ± 0.254                    |
| token efficiency (cl100k)                                                  | 0.875 ± 0.059 | 0.759 ± 0.107     | 0.921 ± 0.046 | 0.725 ± 0.138                    |
| token efficiency + word filter                                             | 0.831 ± 0.060 | 0.650 ± 0.091     | 0.914 ± 0.058 | 0.654 ± 0.114                    |
| number of tokens (cl100k)                                                  | 0.706 ± 0.206 | 0.345 ± 0.369     | 0.838 ± 0.135 | 0.296 ± 0.367                    |
| LLM guesses, no context                                                    | 0.851 ± 0.068 | 0.514 ± 0.127     | 0.969 ± 0.028 | 0.462 ± 0.144                    |
| LLM guesses, own line as context                                           | 0.950 ± 0.022 | 0.846 ± 0.049     | 0.995 ± 0.006 | 0.816 ± 0.054                    |
| LLM guesses, 20 lines of context                                           | 0.963 ± 0.016 | 0.892 ± 0.029     | 0.996 ± 0.003 | 0.874 ± 0.031                    |
| LLM randomness, 20 lines (cost per char / random)                          | 0.968 ± 0.013 | 0.998 ± 0.002     | 0.986 ± 0.006 | 0.988 ± 0.014                    |
| llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) | 0.996 ± 0.002 | 0.996 ± 0.002     | 0.993 ± 0.006 | 0.998 ± 0.001                    |
| logreg: name keywords + token eff + entropy (no LLM)                       | 0.815 ± 0.101 | 0.667 ± 0.126     | 0.883 ± 0.142 | 0.658 ± 0.136                    |
| logreg: same + LLM scores                                                  | 0.982 ± 0.008 | 0.962 ± 0.021     | 0.996 ± 0.005 | 0.978 ± 0.018                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM guesses, no context |   LLM guesses, 20 lines of context |   llmdp-scan as shipped (Stage 0 + guesses AND randomness, fixed thresholds) |   logreg: same + LLM scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|--------------------------:|-----------------------------------:|-----------------------------------------------------------------------------:|----------------------------:|
| Password        | secret (recall)        | 1396 |                       0.08 |                             0.6  |                      0.44 |                               0.89 |                                                                         0.99 |                        0.97 |
| Password        | non-secret (flag rate) | 1761 |                       0    |                             0.05 |                      0.18 |                               0.13 |                                                                         0.09 |                        0.04 |
| Key             | secret (recall)        |  322 |                       0.61 |                             0.91 |                      0.95 |                               0.99 |                                                                         0.99 |                        0.99 |
| Key             | non-secret (flag rate) | 1459 |                       0.01 |                             0.12 |                      0.3  |                               0.17 |                                                                         0.19 |                        0.08 |
| UUID            | secret (recall)        |  906 |                       0.01 |                             0.98 |                      1    |                               1    |                                                                         1    |                        1    |
| UUID            | non-secret (flag rate) |   72 |                       0.01 |                             0.17 |                      0.17 |                               0.1  |                                                                         0.08 |                        0.07 |
| Auth            | secret (recall)        |  281 |                       0.25 |                             0.9  |                      0.91 |                               1    |                                                                         1    |                        1    |
| Auth            | non-secret (flag rate) |  581 |                       0.01 |                             0.06 |                      0.25 |                               0.23 |                                                                         0.17 |                        0.11 |
| Token           | secret (recall)        |  193 |                       0.62 |                             0.81 |                      0.94 |                               0.99 |                                                                         0.98 |                        0.99 |
| Token           | non-secret (flag rate) |  452 |                       0.02 |                             0.08 |                      0.12 |                               0.14 |                                                                         0.26 |                        0.12 |
| Secret          | secret (recall)        |  285 |                       0.64 |                             0.89 |                      0.92 |                               0.99 |                                                                         1    |                        1    |
| Secret          | non-secret (flag rate) |  210 |                       0.01 |                             0.03 |                      0.13 |                               0.09 |                                                                         0.1  |                        0.05 |
| API             | secret (recall)        |   40 |                       0.5  |                             0.75 |                      0.78 |                               0.95 |                                                                         1    |                        1    |
| API             | non-secret (flag rate) |  281 |                       0    |                             0.19 |                      0.24 |                               0.18 |                                                                         0.14 |                        0.13 |
| URL Credentials | secret (recall)        |  114 |                       0    |                             0.39 |                      0.39 |                               0.61 |                                                                         0.96 |                        0.96 |
| URL Credentials | non-secret (flag rate) |  102 |                       0    |                             0    |                      0.01 |                               0.01 |                                                                         0.07 |                        0.03 |
| NTLM Token      | secret (recall)        |  117 |                       0    |                             1    |                      1    |                               1    |                                                                         1    |                        1    |
| Credential      | non-secret (flag rate) |  104 |                       0    |                             0.02 |                      0.24 |                               0.13 |                                                                         0.18 |                        0.1  |
