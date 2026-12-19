# data.csv: 9000 candidates (50.2% secrets), 309 repos (random sample; 0 of the full set dropped for length > 300)

Mean ± std over 10 repo-disjoint 50/50 splits. Thresholds and regressions are fit on the train half for F1 (Gitleaks and the shipped scanner use their fixed thresholds). Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (822 of 4517). precision@6% reweights to a 6% positive rate. LLM: Qwen/Qwen2.5-0.5B; the router sends 67% of candidates to it and its ms is estimated from parts.

|                                                      | precision     | recall        | F1            | precision@6%   | PR-AUC        | FPR@95R       |   ms/cand |
|:-----------------------------------------------------|:--------------|:--------------|:--------------|:---------------|:--------------|:--------------|----------:|
| Gitleaks generic-api-key                             | 0.969 ± 0.025 | 0.448 ± 0.152 | 0.599 ± 0.171 | 0.691 ± 0.126  | 0.738 ± 0.091 | 1.000 ± 0.000 |     0.242 |
| Shannon entropy                                      | 0.571 ± 0.079 | 0.937 ± 0.078 | 0.704 ± 0.053 | 0.074 ± 0.013  | 0.569 ± 0.081 | 0.805 ± 0.086 |     0.006 |
| token efficiency (cl100k)                            | 0.827 ± 0.081 | 0.744 ± 0.059 | 0.778 ± 0.033 | 0.240 ± 0.071  | 0.765 ± 0.044 | 0.927 ± 0.051 |     0.009 |
| token efficiency + word filter                       | 0.807 ± 0.126 | 0.745 ± 0.074 | 0.763 ± 0.037 | 0.246 ± 0.123  | 0.786 ± 0.041 | 1.000 ± 0.000 |     0.041 |
| LLM cost/char, no context                            | 0.701 ± 0.018 | 0.901 ± 0.081 | 0.787 ± 0.034 | 0.124 ± 0.025  | 0.661 ± 0.048 | 0.549 ± 0.120 |     8.272 |
| LLM cost/char, own line as context                   | 0.759 ± 0.030 | 0.935 ± 0.064 | 0.836 ± 0.026 | 0.161 ± 0.038  | 0.778 ± 0.051 | 0.359 ± 0.085 |     8.272 |
| LLM cost/char, 20 lines of context                   | 0.872 ± 0.032 | 0.962 ± 0.015 | 0.915 ± 0.023 | 0.295 ± 0.051  | 0.850 ± 0.040 | 0.155 ± 0.045 |    20.476 |
| Stage 0 + LLM cost/char, 20 lines                    | 0.876 ± 0.030 | 0.966 ± 0.015 | 0.919 ± 0.023 | 0.303 ± 0.054  | 0.868 ± 0.036 | 0.146 ± 0.045 |    20.476 |
| llmdp-scan as shipped (same, fixed threshold 0.65)   | 0.878 ± 0.033 | 0.968 ± 0.011 | 0.920 ± 0.022 | 0.308 ± 0.059  | 0.868 ± 0.036 | 0.146 ± 0.045 |    20.476 |
| same + Nostril word filter (old router)              | 0.949 ± 0.019 | 0.809 ± 0.057 | 0.873 ± 0.041 | 0.537 ± 0.083  | 0.863 ± 0.050 | 1.000 ± 0.000 |    13.837 |
| same + word filter only where slot <= 0              | 0.908 ± 0.027 | 0.938 ± 0.022 | 0.923 ± 0.022 | 0.379 ± 0.066  | 0.886 ± 0.034 | 0.829 ± 0.362 |   139.89  |
| LLM total surprisal, 20 lines                        | 0.873 ± 0.038 | 0.919 ± 0.058 | 0.894 ± 0.022 | 0.302 ± 0.066  | 0.941 ± 0.019 | 0.216 ± 0.035 |    20.476 |
| slot only (value-blind LLM)                          | 0.530 ± 0.069 | 0.888 ± 0.141 | 0.656 ± 0.060 | 0.063 ± 0.005  | 0.531 ± 0.081 | 0.929 ± 0.043 |   139.89  |
| logreg: name keywords + token eff + entropy (no LLM) | 0.621 ± 0.091 | 0.787 ± 0.171 | 0.680 ± 0.074 | 0.096 ± 0.044  | 0.732 ± 0.031 | 0.805 ± 0.079 |     0.041 |
| logreg: keywords + token eff + LLM value scores      | 0.907 ± 0.024 | 0.961 ± 0.019 | 0.933 ± 0.017 | 0.376 ± 0.063  | 0.922 ± 0.020 | 0.105 ± 0.023 |    20.517 |
| logreg: everything incl. slot                        | 0.907 ± 0.014 | 0.822 ± 0.105 | 0.859 ± 0.060 | 0.371 ± 0.052  | 0.919 ± 0.015 | 0.087 ± 0.022 |   139.931 |

## Recall by slice

|                                                      | recall Password   | recall Key    | recall UUID   | recall, human-shaped passwords   |
|:-----------------------------------------------------|:------------------|:--------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                             | 0.051 ± 0.012     | 0.863 ± 0.071 | 0.015 ± 0.008 | 0.003 ± 0.002                    |
| Shannon entropy                                      | 0.746 ± 0.208     | 0.993 ± 0.018 | 1.000 ± 0.000 | 0.722 ± 0.235                    |
| token efficiency (cl100k)                            | 0.259 ± 0.036     | 0.858 ± 0.048 | 0.987 ± 0.006 | 0.006 ± 0.004                    |
| token efficiency + word filter                       | 0.198 ± 0.042     | 0.884 ± 0.062 | 0.980 ± 0.009 | 0.001 ± 0.002                    |
| LLM cost/char, no context                            | 0.703 ± 0.135     | 0.978 ± 0.033 | 0.997 ± 0.008 | 0.564 ± 0.177                    |
| LLM cost/char, own line as context                   | 0.831 ± 0.117     | 0.983 ± 0.029 | 1.000 ± 0.000 | 0.720 ± 0.176                    |
| LLM cost/char, 20 lines of context                   | 0.913 ± 0.021     | 0.991 ± 0.011 | 1.000 ± 0.000 | 0.834 ± 0.034                    |
| Stage 0 + LLM cost/char, 20 lines                    | 0.917 ± 0.024     | 0.991 ± 0.011 | 1.000 ± 0.000 | 0.843 ± 0.044                    |
| llmdp-scan as shipped (same, fixed threshold 0.65)   | 0.925 ± 0.010     | 0.992 ± 0.011 | 1.000 ± 0.000 | 0.850 ± 0.019                    |
| same + Nostril word filter (old router)              | 0.261 ± 0.036     | 0.962 ± 0.030 | 0.990 ± 0.004 | 0.032 ± 0.004                    |
| same + word filter only where slot <= 0              | 0.814 ± 0.030     | 0.993 ± 0.009 | 0.995 ± 0.003 | 0.694 ± 0.036                    |
| LLM total surprisal, 20 lines                        | 0.667 ± 0.179     | 0.994 ± 0.009 | 1.000 ± 0.000 | 0.554 ± 0.222                    |
| slot only (value-blind LLM)                          | 0.953 ± 0.072     | 0.964 ± 0.075 | 0.741 ± 0.262 | 0.934 ± 0.085                    |
| logreg: name keywords + token eff + entropy (no LLM) | 0.504 ± 0.299     | 0.877 ± 0.203 | 0.953 ± 0.068 | 0.417 ± 0.343                    |
| logreg: keywords + token eff + LLM value scores      | 0.851 ± 0.048     | 0.993 ± 0.012 | 0.991 ± 0.013 | 0.819 ± 0.060                    |
| logreg: everything incl. slot                        | 0.879 ± 0.044     | 0.649 ± 0.282 | 0.977 ± 0.021 | 0.849 ± 0.069                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM cost/char, no context |   LLM cost/char, own line as context |   llmdp-scan as shipped (same, fixed threshold 0.65) |   same + Nostril word filter (old router) |   logreg: keywords + token eff + LLM value scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|----------------------------:|-------------------------------------:|-----------------------------------------------------:|------------------------------------------:|--------------------------------------------------:|
| Key             | secret (recall)        | 1219 |                       0.9  |                             0.97 |                        0.99 |                                 1    |                                                 0.99 |                                      0.97 |                                              1    |
| Key             | non-secret (flag rate) | 1115 |                       0.01 |                             0.57 |                        0.63 |                                 0.6  |                                                 0.12 |                                      0.03 |                                              0.13 |
| UUID            | secret (recall)        |  444 |                       0.02 |                             0.99 |                        1    |                                 1    |                                                 1    |                                      0.99 |                                              1    |
| UUID            | non-secret (flag rate) |  923 |                       0.02 |                             0.99 |                        0.03 |                                 0.02 |                                                 0.01 |                                      0.01 |                                              0.01 |
| Password        | secret (recall)        |  476 |                       0.06 |                             0.26 |                        0.76 |                                 0.91 |                                                 0.91 |                                      0.29 |                                              0.9  |
| Password        | non-secret (flag rate) |  565 |                       0    |                             0.11 |                        0.44 |                                 0.33 |                                                 0.17 |                                      0.06 |                                              0.16 |
| Secret          | secret (recall)        |  373 |                       0.87 |                             0.94 |                        0.95 |                                 0.98 |                                                 0.98 |                                      0.93 |                                              0.99 |
| Secret          | non-secret (flag rate) |  102 |                       0    |                             0.03 |                        0.32 |                                 0.2  |                                                 0.13 |                                      0.02 |                                              0.12 |
| Auth            | secret (recall)        |  128 |                       0.29 |                             0.77 |                        0.88 |                                 0.93 |                                                 0.93 |                                      0.77 |                                              0.98 |
| Auth            | non-secret (flag rate) |  196 |                       0.01 |                             0.13 |                        0.58 |                                 0.48 |                                                 0.34 |                                      0.08 |                                              0.26 |
| Token           | secret (recall)        |  135 |                       0.76 |                             0.96 |                        0.96 |                                 0.99 |                                                 0.96 |                                      0.95 |                                              0.99 |
| Token           | non-secret (flag rate) |  138 |                       0.02 |                             0.12 |                        0.66 |                                 0.47 |                                                 0.28 |                                      0.07 |                                              0.18 |
| API             | secret (recall)        |   38 |                       0.13 |                             0.89 |                        0.97 |                                 1    |                                                 1    |                                      0.97 |                                              1    |
| API             | non-secret (flag rate) |  137 |                       0.02 |                             0.21 |                        0.56 |                                 0.33 |                                                 0.2  |                                      0.09 |                                              0.21 |
| URL Credentials | secret (recall)        |   28 |                       0    |                             0.46 |                        0.93 |                                 0.71 |                                                 0.75 |                                      0.46 |                                              0.96 |
| URL Credentials | non-secret (flag rate) |   20 |                       0    |                             0    |                        0.95 |                                 0.15 |                                                 0.05 |                                      0    |                                              0.05 |
| Credential      | non-secret (flag rate) |   36 |                       0.03 |                             0.08 |                        0.56 |                                 0.58 |                                                 0.39 |                                      0.06 |                                              0.39 |
| AWS Client ID   | secret (recall)        |   31 |                       0.06 |                             0.81 |                        0.9  |                                 1    |                                                 0.97 |                                      0.81 |                                              1    |
