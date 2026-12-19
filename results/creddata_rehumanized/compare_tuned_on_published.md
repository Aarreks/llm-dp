# data.csv: 9000 candidates (50.2% secrets), 309 repos (random sample; 0 of the full set dropped for length > 300)

Mean ± std over 10 repo-disjoint 50/50 splits. Thresholds and regressions are fit on the train half of results/creddata for F1 (Gitleaks and the shipped scanner use their fixed thresholds). Human-shaped = true credentials whose class mask looks like Word, Word123 or word-word (822 of 4517). precision@6% reweights to a 6% positive rate. LLM: Qwen/Qwen2.5-0.5B; the router sends 67% of candidates to it and its ms is estimated from parts.

|                                                      | precision     | recall        | F1            | precision@6%   | PR-AUC        | FPR@95R       |   ms/cand |
|:-----------------------------------------------------|:--------------|:--------------|:--------------|:---------------|:--------------|:--------------|----------:|
| Gitleaks generic-api-key                             | 0.969 ± 0.025 | 0.448 ± 0.152 | 0.599 ± 0.171 | 0.691 ± 0.126  | 0.738 ± 0.091 | 1.000 ± 0.000 |     0.242 |
| Shannon entropy                                      | 0.572 ± 0.077 | 0.934 ± 0.077 | 0.704 ± 0.052 | 0.075 ± 0.013  | 0.569 ± 0.081 | 0.805 ± 0.098 |     0.006 |
| token efficiency (cl100k)                            | 0.699 ± 0.144 | 0.795 ± 0.075 | 0.730 ± 0.052 | 0.154 ± 0.102  | 0.765 ± 0.044 | 0.527 ± 0.133 |     0.009 |
| token efficiency + word filter                       | 0.692 ± 0.136 | 0.777 ± 0.075 | 0.721 ± 0.059 | 0.144 ± 0.081  | 0.786 ± 0.041 | 0.825 ± 0.300 |     0.041 |
| LLM cost/char, no context                            | 0.775 ± 0.042 | 0.831 ± 0.061 | 0.801 ± 0.048 | 0.174 ± 0.032  | 0.661 ± 0.048 | 0.320 ± 0.102 |     8.272 |
| LLM cost/char, own line as context                   | 0.831 ± 0.033 | 0.855 ± 0.077 | 0.842 ± 0.049 | 0.233 ± 0.051  | 0.778 ± 0.051 | 0.179 ± 0.058 |     8.272 |
| LLM cost/char, 20 lines of context                   | 0.894 ± 0.036 | 0.906 ± 0.041 | 0.899 ± 0.029 | 0.349 ± 0.079  | 0.850 ± 0.040 | 0.103 ± 0.039 |    20.476 |
| Stage 0 + LLM cost/char, 20 lines                    | 0.901 ± 0.036 | 0.906 ± 0.034 | 0.903 ± 0.026 | 0.366 ± 0.081  | 0.868 ± 0.036 | 0.095 ± 0.036 |    20.476 |
| llmdp-scan as shipped (same, fixed threshold 0.65)   | 0.878 ± 0.033 | 0.968 ± 0.011 | 0.920 ± 0.022 | 0.308 ± 0.059  | 0.868 ± 0.036 | 0.095 ± 0.036 |    20.476 |
| same + Nostril word filter (old router)              | 0.952 ± 0.020 | 0.803 ± 0.055 | 0.871 ± 0.040 | 0.556 ± 0.095  | 0.863 ± 0.050 | 0.718 ± 0.455 |    13.837 |
| same + word filter only where slot <= 0              | 0.925 ± 0.027 | 0.895 ± 0.046 | 0.910 ± 0.032 | 0.439 ± 0.087  | 0.886 ± 0.034 | 0.068 ± 0.026 |   139.89  |
| LLM total surprisal, 20 lines                        | 0.914 ± 0.022 | 0.883 ± 0.036 | 0.898 ± 0.025 | 0.395 ± 0.045  | 0.941 ± 0.019 | 0.082 ± 0.015 |    20.476 |
| slot only (value-blind LLM)                          | 0.530 ± 0.069 | 0.888 ± 0.141 | 0.656 ± 0.060 | 0.063 ± 0.005  | 0.531 ± 0.081 | 0.929 ± 0.043 |   139.89  |
| logreg: name keywords + token eff + entropy (no LLM) | 0.680 ± 0.095 | 0.722 ± 0.079 | 0.694 ± 0.057 | 0.122 ± 0.050  | 0.757 ± 0.033 | 0.487 ± 0.119 |     0.041 |
| logreg: keywords + token eff + LLM value scores      | 0.951 ± 0.018 | 0.824 ± 0.054 | 0.882 ± 0.039 | 0.546 ± 0.082  | 0.930 ± 0.020 | 0.036 ± 0.010 |    20.517 |
| logreg: everything incl. slot                        | 0.949 ± 0.020 | 0.799 ± 0.065 | 0.866 ± 0.043 | 0.537 ± 0.089  | 0.928 ± 0.024 | 0.035 ± 0.011 |   139.931 |

## Recall by slice

|                                                      | recall Password   | recall Key    | recall UUID   | recall, human-shaped passwords   |
|:-----------------------------------------------------|:------------------|:--------------|:--------------|:---------------------------------|
| Gitleaks generic-api-key                             | 0.051 ± 0.012     | 0.863 ± 0.071 | 0.015 ± 0.008 | 0.003 ± 0.002                    |
| Shannon entropy                                      | 0.734 ± 0.207     | 0.993 ± 0.018 | 1.000 ± 0.000 | 0.706 ± 0.232                    |
| token efficiency (cl100k)                            | 0.294 ± 0.049     | 0.923 ± 0.066 | 0.995 ± 0.007 | 0.025 ± 0.024                    |
| token efficiency + word filter                       | 0.215 ± 0.041     | 0.923 ± 0.066 | 0.987 ± 0.005 | 0.003 ± 0.003                    |
| LLM cost/char, no context                            | 0.501 ± 0.039     | 0.971 ± 0.029 | 0.965 ± 0.013 | 0.270 ± 0.032                    |
| LLM cost/char, own line as context                   | 0.613 ± 0.080     | 0.971 ± 0.035 | 0.985 ± 0.027 | 0.391 ± 0.107                    |
| LLM cost/char, 20 lines of context                   | 0.777 ± 0.059     | 0.977 ± 0.019 | 0.999 ± 0.002 | 0.612 ± 0.087                    |
| Stage 0 + LLM cost/char, 20 lines                    | 0.760 ± 0.055     | 0.977 ± 0.019 | 1.000 ± 0.000 | 0.588 ± 0.079                    |
| llmdp-scan as shipped (same, fixed threshold 0.65)   | 0.925 ± 0.010     | 0.992 ± 0.011 | 1.000 ± 0.000 | 0.850 ± 0.019                    |
| same + Nostril word filter (old router)              | 0.260 ± 0.036     | 0.959 ± 0.029 | 0.990 ± 0.004 | 0.030 ± 0.005                    |
| same + word filter only where slot <= 0              | 0.701 ± 0.059     | 0.978 ± 0.019 | 0.995 ± 0.003 | 0.522 ± 0.070                    |
| LLM total surprisal, 20 lines                        | 0.479 ± 0.043     | 0.993 ± 0.009 | 1.000 ± 0.000 | 0.315 ± 0.056                    |
| slot only (value-blind LLM)                          | 0.953 ± 0.072     | 0.964 ± 0.075 | 0.741 ± 0.262 | 0.934 ± 0.085                    |
| logreg: name keywords + token eff + entropy (no LLM) | 0.259 ± 0.045     | 0.877 ± 0.124 | 0.977 ± 0.019 | 0.007 ± 0.007                    |
| logreg: keywords + token eff + LLM value scores      | 0.309 ± 0.043     | 0.966 ± 0.032 | 0.996 ± 0.007 | 0.034 ± 0.019                    |
| logreg: everything incl. slot                        | 0.332 ± 0.047     | 0.891 ± 0.102 | 0.993 ± 0.007 | 0.064 ± 0.026                    |

## Per category (split 0, test half)

| category        | label                  |    n |   Gitleaks generic-api-key |   token efficiency + word filter |   LLM cost/char, no context |   LLM cost/char, own line as context |   llmdp-scan as shipped (same, fixed threshold 0.65) |   same + Nostril word filter (old router) |   logreg: keywords + token eff + LLM value scores |
|:----------------|:-----------------------|-----:|---------------------------:|---------------------------------:|----------------------------:|-------------------------------------:|-----------------------------------------------------:|------------------------------------------:|--------------------------------------------------:|
| Key             | secret (recall)        | 1219 |                       0.9  |                             0.98 |                        0.98 |                                 0.99 |                                                 0.99 |                                      0.97 |                                              0.98 |
| Key             | non-secret (flag rate) | 1115 |                       0.01 |                             0.58 |                        0.29 |                                 0.22 |                                                 0.12 |                                      0.03 |                                              0.03 |
| UUID            | secret (recall)        |  444 |                       0.02 |                             0.99 |                        0.97 |                                 1    |                                                 1    |                                      0.99 |                                              1    |
| UUID            | non-secret (flag rate) |  923 |                       0.02 |                             0.99 |                        0.01 |                                 0.01 |                                                 0.01 |                                      0.01 |                                              0.01 |
| Password        | secret (recall)        |  476 |                       0.06 |                             0.27 |                        0.53 |                                 0.64 |                                                 0.91 |                                      0.29 |                                              0.33 |
| Password        | non-secret (flag rate) |  565 |                       0    |                             0.12 |                        0.27 |                                 0.2  |                                                 0.17 |                                      0.06 |                                              0.04 |
| Secret          | secret (recall)        |  373 |                       0.87 |                             0.94 |                        0.92 |                                 0.93 |                                                 0.98 |                                      0.93 |                                              0.94 |
| Secret          | non-secret (flag rate) |  102 |                       0    |                             0.03 |                        0.21 |                                 0.15 |                                                 0.13 |                                      0.02 |                                              0.06 |
| Auth            | secret (recall)        |  128 |                       0.29 |                             0.77 |                        0.65 |                                 0.74 |                                                 0.93 |                                      0.77 |                                              0.8  |
| Auth            | non-secret (flag rate) |  196 |                       0.01 |                             0.15 |                        0.49 |                                 0.39 |                                                 0.34 |                                      0.08 |                                              0.1  |
| Token           | secret (recall)        |  135 |                       0.76 |                             0.97 |                        0.93 |                                 0.95 |                                                 0.96 |                                      0.95 |                                              0.97 |
| Token           | non-secret (flag rate) |  138 |                       0.02 |                             0.14 |                        0.48 |                                 0.37 |                                                 0.28 |                                      0.06 |                                              0.07 |
| API             | secret (recall)        |   38 |                       0.13 |                             0.95 |                        0.18 |                                 0.34 |                                                 1    |                                      0.97 |                                              0.97 |
| API             | non-secret (flag rate) |  137 |                       0.02 |                             0.23 |                        0.41 |                                 0.18 |                                                 0.2  |                                      0.08 |                                              0.09 |
| URL Credentials | secret (recall)        |   28 |                       0    |                             0.46 |                        0.68 |                                 0.61 |                                                 0.75 |                                      0.46 |                                              0.54 |
| URL Credentials | non-secret (flag rate) |   20 |                       0    |                             0    |                        0.45 |                                 0.05 |                                                 0.05 |                                      0    |                                              0.05 |
| Credential      | non-secret (flag rate) |   36 |                       0.03 |                             0.08 |                        0.47 |                                 0.44 |                                                 0.39 |                                      0.06 |                                              0.06 |
| AWS Client ID   | secret (recall)        |   31 |                       0.06 |                             0.81 |                        0.84 |                                 0.87 |                                                 0.97 |                                      0.81 |                                              0.81 |
